import pytest
from rest_framework.test import APIClient

from accounts.models import User
from catalog.tests.helpers import call, login, make_book
from engagement.models import Bookmark, Rating
from reading.models import LibraryEntry

pytestmark = pytest.mark.django_db


@pytest.fixture
def reader_client(client: APIClient, reader: User) -> APIClient:
    login(client, reader)
    return client


def _in_library(reader: User, pages: int = 5):  # type: ignore[no-untyped-def]
    book = make_book(pages=pages)
    LibraryEntry.objects.create(user=reader, book=book)
    return book


# --- bookmarks -----------------------------------------------------------------------------


def test_bookmark_with_and_without_a_note_appears_in_the_list(
    reader_client: APIClient, reader: User
) -> None:
    book = _in_library(reader)

    plain = call(reader_client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 2})
    noted = call(
        reader_client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 4, "note": "Good"}
    )

    assert (plain.status_code, noted.status_code) == (201, 201)
    rows = reader_client.get("/api/bookmarks/").json()
    assert [(r["page"], r["note"], r["book_title"]) for r in rows] == [
        (2, "", book.title),
        (4, "Good", book.title),
    ]


def test_bookmark_list_can_be_limited_to_one_book(reader_client: APIClient, reader: User) -> None:
    a, b = _in_library(reader), _in_library(reader)
    Bookmark.objects.create(user=reader, book=a, page=1)
    Bookmark.objects.create(user=reader, book=b, page=1)

    rows = reader_client.get("/api/bookmarks/", {"book_id": a.pk}).json()

    assert [r["book_id"] for r in rows] == [a.pk]


def test_duplicate_and_out_of_range_bookmarks_are_rejected(
    reader_client: APIClient, reader: User
) -> None:
    book = _in_library(reader, pages=3)
    call(reader_client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 2})

    dup = call(reader_client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 2})
    high = call(reader_client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 4})
    zero = call(reader_client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 0})

    assert [dup.status_code, high.status_code, zero.status_code] == [400, 400, 400]
    assert "already bookmarked" in dup.json()["error"]["fields"]["page"][0]
    assert Bookmark.objects.count() == 1


def test_bookmark_needs_the_book_in_the_library_and_a_real_book(
    reader_client: APIClient,
) -> None:
    book = make_book()

    not_in_library = call(reader_client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 1})
    unknown = call(reader_client, "post", "/api/bookmarks/", {"book_id": 999999, "page": 1})

    assert not_in_library.status_code == 400
    assert unknown.status_code == 404


def test_a_note_can_be_edited_and_is_limited_to_500_characters(
    reader_client: APIClient, reader: User
) -> None:
    book = _in_library(reader)
    mark = Bookmark.objects.create(user=reader, book=book, page=1, note="old")

    ok = call(reader_client, "patch", f"/api/bookmarks/{mark.pk}/", {"note": "new"})
    too_long = call(reader_client, "patch", f"/api/bookmarks/{mark.pk}/", {"note": "x" * 501})

    assert ok.status_code == 200
    assert too_long.status_code == 400
    mark.refresh_from_db()
    assert mark.note == "new"


def test_html_in_a_note_is_returned_unchanged_as_text(
    reader_client: APIClient, reader: User
) -> None:
    book = _in_library(reader)

    body = call(
        reader_client,
        "post",
        "/api/bookmarks/",
        {"book_id": book.pk, "page": 1, "note": "<script>alert(1)</script>"},
    ).json()

    assert body["note"] == "<script>alert(1)</script>"


def test_a_bookmark_can_be_deleted(reader_client: APIClient, reader: User) -> None:
    mark = Bookmark.objects.create(user=reader, book=_in_library(reader), page=1)

    assert call(reader_client, "delete", f"/api/bookmarks/{mark.pk}/").status_code == 204
    assert not Bookmark.objects.exists()


def test_someone_elses_bookmark_is_not_found(client: APIClient, reader: User) -> None:
    other = User.objects.create_user("o@example.test", "O", "correct-horse-battery")
    book = make_book()
    LibraryEntry.objects.create(user=other, book=book)
    theirs = Bookmark.objects.create(user=other, book=book, page=1, note="private")
    login(client, reader)

    assert client.get("/api/bookmarks/").json() == []
    assert call(client, "patch", f"/api/bookmarks/{theirs.pk}/", {"note": "x"}).status_code == 404
    assert call(client, "delete", f"/api/bookmarks/{theirs.pk}/").status_code == 404
    theirs.refresh_from_db()
    assert theirs.note == "private"


def test_admins_cannot_use_bookmarks_or_ratings(client: APIClient, admin: User) -> None:
    book = make_book()
    login(client, admin)

    assert client.get("/api/bookmarks/").status_code == 403
    assert (
        call(client, "post", "/api/bookmarks/", {"book_id": book.pk, "page": 1}).status_code == 403
    )
    assert call(client, "put", f"/api/books/{book.pk}/rating/", {"value": 3}).status_code == 403


# --- ratings -------------------------------------------------------------------------------


def test_a_rating_is_saved_and_changing_it_replaces_the_old_one(
    reader_client: APIClient, reader: User
) -> None:
    book = _in_library(reader)

    first = call(reader_client, "put", f"/api/books/{book.pk}/rating/", {"value": 2})
    second = call(reader_client, "put", f"/api/books/{book.pk}/rating/", {"value": 5})

    assert first.json() == {"my_rating": 2, "rating_avg": 2.0, "rating_count": 1}
    assert second.json() == {"my_rating": 5, "rating_avg": 5.0, "rating_count": 1}
    assert Rating.objects.filter(user=reader, book=book).count() == 1


@pytest.mark.parametrize("bad", [0, 6, 3.5, "abc", "", None, -1, True])
def test_invalid_ratings_are_rejected_and_the_old_value_stays(
    reader_client: APIClient, reader: User, bad: object
) -> None:
    book = _in_library(reader)
    Rating.objects.create(user=reader, book=book, value=3)

    response = call(reader_client, "put", f"/api/books/{book.pk}/rating/", {"value": bad})

    assert response.status_code == 400
    assert Rating.objects.get(user=reader, book=book).value == 3


def test_the_average_counts_every_reader_once(reader_client: APIClient, reader: User) -> None:
    book = _in_library(reader)
    for n, value in enumerate((5, 4)):
        other = User.objects.create_user(f"o{n}@example.test", "O", "correct-horse-battery")
        Rating.objects.create(user=other, book=book, value=value)

    body = call(reader_client, "put", f"/api/books/{book.pk}/rating/", {"value": 4}).json()

    assert (body["rating_avg"], body["rating_count"]) == (4.3, 3)


def test_rating_needs_the_book_in_the_library(reader_client: APIClient) -> None:
    book = make_book()

    assert (
        call(reader_client, "put", f"/api/books/{book.pk}/rating/", {"value": 3}).status_code == 400
    )
    assert call(reader_client, "put", "/api/books/999999/rating/", {"value": 3}).status_code == 404


def test_a_rating_persists_across_logout_and_login(client: APIClient, reader: User) -> None:
    book = _in_library(reader)
    login(client, reader)
    call(client, "put", f"/api/books/{book.pk}/rating/", {"value": 4})
    call(client, "post", "/api/auth/logout/")
    login(client, reader)

    assert client.get(f"/api/books/{book.pk}/").json()["my_rating"] == 4
