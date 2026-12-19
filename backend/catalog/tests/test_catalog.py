import pytest
from rest_framework.test import APIClient

from accounts.models import User
from catalog.models import Book
from catalog.tests.helpers import login, make_book
from engagement.models import Rating
from reading.models import LibraryEntry

pytestmark = pytest.mark.django_db


@pytest.fixture
def reader_client(client: APIClient, reader: User) -> APIClient:
    login(client, reader)
    return client


def _titles(client: APIClient, **params: str) -> list[str]:
    response = client.get("/api/books/", params)
    assert response.status_code == 200, response.content
    return [b["title"] for b in response.json()["results"]]


def test_catalog_lists_cover_title_author_category_and_page_count(
    reader_client: APIClient,
) -> None:
    book = make_book(title="Dune", author="Frank", category="SciFi", pages=4)
    book.cover_url = "https://example.test/dune.png"
    book.save()

    row = reader_client.get("/api/books/").json()["results"][0]

    assert row == {
        "id": book.pk,
        "title": "Dune",
        "author": "Frank",
        "category": "SciFi",
        "cover_url": "https://example.test/dune.png",
        "page_count": 4,
        "rating_avg": None,
        "rating_count": 0,
        "in_library": False,
        "can_read": True,
        "price": 0.0,
    }


def test_catalog_is_paginated_and_the_page_size_is_capped(reader_client: APIClient) -> None:
    for n in range(60):
        Book.objects.create(title=f"B{n:02d}", author="A", category="C")

    first = reader_client.get("/api/books/").json()
    huge = reader_client.get("/api/books/", {"page_size": 1000}).json()
    last = reader_client.get("/api/books/", {"page": 2, "page_size": 50}).json()

    assert (first["page_size"], len(first["results"]), first["count"]) == (12, 12, 60)
    assert (huge["page_size"], len(huge["results"])) == (50, 50)
    assert len(last["results"]) == 10


def test_search_matches_title_or_author_ignoring_case(reader_client: APIClient) -> None:
    make_book(title="Moby Dick", author="Melville")
    make_book(title="Other", author="Herman MELVILLE II")
    make_book(title="Unrelated", author="Nobody")

    assert sorted(_titles(reader_client, q="melville")) == ["Moby Dick", "Other"]
    assert _titles(reader_client, q="MOBY") == ["Moby Dick"]


def test_category_filter_works_alone_and_with_search(reader_client: APIClient) -> None:
    make_book(title="Alpha", category="Fiction")
    make_book(title="Alpine", category="Science")
    make_book(title="Beta", category="Science")

    assert sorted(_titles(reader_client, category="Science")) == ["Alpine", "Beta"]
    assert _titles(reader_client, category="Science", q="alp") == ["Alpine"]
    assert _titles(reader_client, category="Nope") == []


@pytest.mark.parametrize(
    "text", ["' OR 1=1 --", "%", "_", "<script>alert(1)</script>", "\\", "日本"]
)
def test_search_text_is_literal_and_never_an_error(reader_client: APIClient, text: str) -> None:
    make_book(title="Plain", author="Someone")

    assert _titles(reader_client, q=text) == []


def test_percent_sign_matches_only_a_literal_percent(reader_client: APIClient) -> None:
    make_book(title="100% Sure")
    make_book(title="Plain")

    assert _titles(reader_client, q="%") == ["100% Sure"]


def test_empty_query_returns_everything_and_overlong_query_is_rejected(
    reader_client: APIClient,
) -> None:
    make_book(title="Plain")

    assert _titles(reader_client, q="") == ["Plain"]
    assert reader_client.get("/api/books/", {"q": "x" * 101}).status_code == 400


def test_categories_are_listed_once_each(reader_client: APIClient) -> None:
    make_book(title="A", category="Zoology")
    make_book(title="B", category="Art")
    make_book(title="C", category="Art")

    body = reader_client.get("/api/books/categories/").json()

    assert body == {"categories": ["Art", "Zoology"]}


def test_average_rating_and_count_are_exact(client: APIClient, reader: User) -> None:
    book = make_book(pages=3)  # 3 pages must not inflate the rating count
    rated = [
        User.objects.create_user(f"r{n}@example.test", f"R{n}", "correct-horse-battery")
        for n in range(3)
    ]
    for user, value in zip(rated, (5, 4, 4), strict=True):
        Rating.objects.create(user=user, book=book, value=value)
    login(client, reader)

    row = client.get("/api/books/").json()["results"][0]

    assert row["rating_count"] == 3
    assert row["rating_avg"] == 4.3  # (5 + 4 + 4) / 3 rounded to one decimal


def test_in_library_flag_is_per_reader(client: APIClient, reader: User) -> None:
    book = make_book()
    other = User.objects.create_user("o@example.test", "Other", "correct-horse-battery")
    LibraryEntry.objects.create(user=other, book=book)
    login(client, reader)

    assert client.get("/api/books/").json()["results"][0]["in_library"] is False
    LibraryEntry.objects.create(user=reader, book=book)
    assert client.get("/api/books/").json()["results"][0]["in_library"] is True


def test_detail_has_chapters_and_the_readers_own_state(
    reader_client: APIClient, reader: User
) -> None:
    book = make_book(pages=6, chapters={1: "Beginnings", 4: "Middles"})
    LibraryEntry.objects.create(user=reader, book=book, last_page=4)
    Rating.objects.create(user=reader, book=book, value=3)

    body = reader_client.get(f"/api/books/{book.pk}/").json()

    assert body["chapters"] == [
        {"title": "Beginnings", "page": 1},
        {"title": "Middles", "page": 4},
    ]
    assert body["my_rating"] == 3
    assert body["my_library"]["status"] == "PENDING"


def test_detail_of_a_book_without_chapters_has_an_empty_list(reader_client: APIClient) -> None:
    book = make_book()

    body = reader_client.get(f"/api/books/{book.pk}/").json()

    assert body["chapters"] == []
    assert body["my_library"] is None
    assert body["my_rating"] is None


def test_unknown_book_is_a_clean_404(reader_client: APIClient) -> None:
    response = reader_client.get("/api/books/999999/")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_one_page_at_a_time_and_out_of_range_is_404(reader_client: APIClient) -> None:
    book = make_book(pages=3, chapters={2: "Second"})

    page2 = reader_client.get(f"/api/books/{book.pk}/pages/2/").json()

    assert page2 == {
        "number": 2,
        "page_count": 3,
        "chapter_title": "Second",
        "text": "Text of page 2 of The Test Book.",
    }
    for number in (0, 4, 999):
        assert reader_client.get(f"/api/books/{book.pk}/pages/{number}/").status_code == 404


def test_admin_cannot_use_the_reader_catalog(client: APIClient, admin: User) -> None:
    book = make_book()
    login(client, admin)

    assert client.get("/api/books/").status_code == 403
    assert client.get(f"/api/books/{book.pk}/").status_code == 403
    assert client.get(f"/api/books/{book.pk}/pages/1/").status_code == 403


def test_catalog_can_be_sorted(reader_client: APIClient, reader: User) -> None:
    long_book = make_book(title="Bravo", pages=9)
    short_book = make_book(title="Alpha", pages=2)
    mid_book = make_book(title="Charlie", pages=5)
    Rating.objects.create(user=reader, book=mid_book, value=5)
    Rating.objects.create(user=reader, book=long_book, value=3)

    assert _titles(reader_client, sort="title") == ["Alpha", "Bravo", "Charlie"]
    assert _titles(reader_client, sort="rating") == ["Charlie", "Bravo", "Alpha"]
    assert _titles(reader_client, sort="shortest") == ["Alpha", "Charlie", "Bravo"]
    assert _titles(reader_client, sort="longest") == ["Bravo", "Charlie", "Alpha"]
    assert _titles(reader_client, sort="newest") == ["Charlie", "Alpha", "Bravo"]
    assert short_book.pk
    assert reader_client.get("/api/books/", {"sort": "nonsense"}).status_code == 400
