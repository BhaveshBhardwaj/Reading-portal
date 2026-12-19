import pytest
from rest_framework.test import APIClient

from accounts.models import User
from catalog.models import Book
from catalog.tests.helpers import book_payload, call, login, make_book
from engagement.models import Bookmark, Rating
from reading.models import LibraryEntry, ReadingEvent
from reading.progress import percent

pytestmark = pytest.mark.django_db


@pytest.fixture
def reader_client(client: APIClient, reader: User) -> APIClient:
    login(client, reader)
    return client


def _open(client: APIClient, book: Book) -> dict[str, object]:
    response = call(client, "post", f"/api/books/{book.pk}/open/")
    assert response.status_code == 200, response.content
    return response.json()  # type: ignore[no-any-return]


def _turn(client: APIClient, book: Book, page: int) -> dict[str, object]:
    response = call(client, "put", f"/api/library/{book.pk}/progress/", {"page": page})
    assert response.status_code == 200, response.content
    return response.json()  # type: ignore[no-any-return]


# --- percent (BR-05) -----------------------------------------------------------------------


@pytest.mark.parametrize(
    ("page", "count", "expected"),
    [(45, 200, 22), (1, 3, 33), (2, 3, 66), (3, 3, 100), (1, 1, 100), (0, 10, 0), (5, 0, 0)],
)
def test_percent_is_floored(page: int, count: int, expected: int) -> None:
    assert percent(page, count) == expected


# --- opening a book ------------------------------------------------------------------------


def test_opening_a_new_book_adds_it_as_reading_on_page_one(
    reader_client: APIClient, reader: User
) -> None:
    book = make_book(pages=5)

    body = _open(reader_client, book)

    assert body["last_page"] == 1
    assert body["page_count"] == 5
    assert body["status"] == "READING"
    entry = LibraryEntry.objects.get(user=reader, book=book)
    assert (entry.status, entry.last_page, entry.furthest_page) == ("READING", 1, 1)


def test_opening_twice_makes_one_entry(reader_client: APIClient, reader: User) -> None:
    book = make_book()

    _open(reader_client, book)
    _open(reader_client, book)

    assert LibraryEntry.objects.filter(user=reader, book=book).count() == 1


def test_opening_a_pending_book_makes_it_reading(reader_client: APIClient, reader: User) -> None:
    book = make_book()
    call(reader_client, "post", "/api/library/", {"book_id": book.pk})

    assert _open(reader_client, book)["status"] == "READING"


def test_a_one_page_book_is_completed_when_shown(reader_client: APIClient) -> None:
    book = make_book(pages=1)

    body = _open(reader_client, book)

    assert (body["status"], body["percent"]) == ("COMPLETED", 100)


def test_opening_returns_chapters_and_bookmarked_pages(
    reader_client: APIClient, reader: User
) -> None:
    book = make_book(pages=4, chapters={1: "One", 3: "Three"})
    _open(reader_client, book)
    Bookmark.objects.create(user=reader, book=book, page=2)

    body = _open(reader_client, book)

    assert body["chapters"] == [{"title": "One", "page": 1}, {"title": "Three", "page": 3}]
    assert body["bookmarked_pages"] == [2]


def test_opening_an_unknown_book_is_404(reader_client: APIClient) -> None:
    assert call(reader_client, "post", "/api/books/999999/open/").status_code == 404


# --- turning pages (FR-027, FR-029) --------------------------------------------------------


def test_every_page_turn_is_saved_on_the_server_and_logged(
    reader_client: APIClient, reader: User
) -> None:
    book = make_book(pages=5)
    _open(reader_client, book)

    for page in (2, 3, 2):
        _turn(reader_client, book, page)

    assert LibraryEntry.objects.get(user=reader, book=book).last_page == 2
    assert (
        list(ReadingEvent.objects.filter(user=reader).values_list("page", flat=True))
        == [2, 3, 2][::-1]
    )


def test_reaching_the_last_page_completes_and_going_back_does_not_undo_it(
    reader_client: APIClient, reader: User
) -> None:
    book = make_book(pages=3)
    _open(reader_client, book)

    assert _turn(reader_client, book, 2)["status"] == "READING"
    done = _turn(reader_client, book, 3)
    assert (done["status"], done["percent"]) == ("COMPLETED", 100)
    back = _turn(reader_client, book, 1)

    assert back["status"] == "COMPLETED"
    entry = LibraryEntry.objects.get(user=reader, book=book)
    assert (entry.last_page, entry.furthest_page) == (1, 3)


@pytest.mark.parametrize("page", [0, 4, -1, 1000])
def test_out_of_range_pages_are_rejected_and_nothing_is_saved(
    reader_client: APIClient, reader: User, page: int
) -> None:
    book = make_book(pages=3)
    _open(reader_client, book)

    response = call(reader_client, "put", f"/api/library/{book.pk}/progress/", {"page": page})

    assert response.status_code == 400
    assert "page" in response.json()["error"]["fields"]
    assert LibraryEntry.objects.get(user=reader, book=book).last_page == 1
    assert not ReadingEvent.objects.exists()


@pytest.mark.parametrize("bad", ["abc", 1.5, None, "", [1]])
def test_non_integer_pages_are_rejected(reader_client: APIClient, bad: object) -> None:
    book = make_book(pages=3)
    _open(reader_client, book)

    response = call(reader_client, "put", f"/api/library/{book.pk}/progress/", {"page": bad})

    assert response.status_code == 400


def test_saving_progress_for_a_book_not_in_the_library_is_404(reader_client: APIClient) -> None:
    book = make_book()

    response = call(reader_client, "put", f"/api/library/{book.pk}/progress/", {"page": 2})

    assert response.status_code == 404


def test_progress_is_per_reader_and_last_write_wins(client: APIClient, reader: User) -> None:
    book = make_book(pages=10)
    other = User.objects.create_user("two@example.test", "Two", "correct-horse-battery")
    other_client = APIClient(enforce_csrf_checks=True)
    login(client, reader)
    login(other_client, other)
    _open(client, book)
    _open(other_client, book)

    _turn(client, book, 4)
    _turn(other_client, book, 7)
    _turn(client, book, 5)

    assert LibraryEntry.objects.get(user=reader, book=book).last_page == 5
    assert LibraryEntry.objects.get(user=other, book=book).last_page == 7


def test_the_saved_page_survives_logout_and_a_new_session(client: APIClient, reader: User) -> None:
    book = make_book(pages=10)
    login(client, reader)
    _open(client, book)
    _turn(client, book, 6)
    call(client, "post", "/api/auth/logout/")

    second_device = APIClient(enforce_csrf_checks=True)
    login(second_device, reader)

    assert _open(second_device, book)["last_page"] == 6


def test_a_shortened_book_resumes_at_its_last_page(
    client: APIClient, reader: User, admin: User
) -> None:
    book = make_book(pages=10)
    login(client, reader)
    _open(client, book)
    _turn(client, book, 8)
    admin_client = APIClient(enforce_csrf_checks=True)
    login(admin_client, admin)
    assert (
        call(
            admin_client, "put", f"/api/admin/books/{book.pk}/", book_payload(page_total=4)
        ).status_code
        == 200
    )

    body = _open(client, book)

    assert body["last_page"] == 4
    assert body["page_count"] == 4
    listed = client.get("/api/library/").json()[0]
    assert listed["last_page"] == 4


# --- the library (FR-014 to FR-017) --------------------------------------------------------


def test_adding_a_book_creates_a_pending_entry_at_zero_percent(
    reader_client: APIClient,
) -> None:
    book = make_book(pages=10)

    response = call(reader_client, "post", "/api/library/", {"book_id": book.pk})

    assert response.status_code == 201
    body = response.json()
    assert (body["status"], body["percent"], body["last_page"]) == ("PENDING", 0, 1)


def test_adding_twice_does_not_duplicate(reader_client: APIClient, reader: User) -> None:
    book = make_book()
    call(reader_client, "post", "/api/library/", {"book_id": book.pk})

    again = call(reader_client, "post", "/api/library/", {"book_id": book.pk})

    assert again.status_code == 200
    assert LibraryEntry.objects.filter(user=reader).count() == 1


def test_adding_an_unknown_book_or_bad_id_is_rejected(reader_client: APIClient) -> None:
    assert call(reader_client, "post", "/api/library/", {"book_id": 999999}).status_code == 404
    assert call(reader_client, "post", "/api/library/", {"book_id": "x"}).status_code == 400
    assert call(reader_client, "post", "/api/library/", {}).status_code == 400


def test_the_library_lists_only_the_callers_entries(client: APIClient, reader: User) -> None:
    mine, theirs = make_book(title="Mine"), make_book(title="Theirs")
    other = User.objects.create_user("o@example.test", "O", "correct-horse-battery")
    LibraryEntry.objects.create(user=reader, book=mine)
    LibraryEntry.objects.create(user=other, book=theirs)
    login(client, reader)

    titles = [row["title"] for row in client.get("/api/library/").json()]

    assert titles == ["Mine"]


def test_the_library_can_be_filtered_by_status(reader_client: APIClient, reader: User) -> None:
    for title, status in (("A", "PENDING"), ("B", "READING"), ("C", "COMPLETED")):
        LibraryEntry.objects.create(user=reader, book=make_book(title=title), status=status)

    reading = reader_client.get("/api/library/", {"status": "READING"}).json()

    assert [row["title"] for row in reading] == ["B"]
    assert reader_client.get("/api/library/", {"status": "NONSENSE"}).json() == []


def test_status_can_be_set_manually_without_moving_the_page(
    reader_client: APIClient, reader: User
) -> None:
    book = make_book(pages=10)
    _open(reader_client, book)
    _turn(reader_client, book, 4)

    response = call(reader_client, "patch", f"/api/library/{book.pk}/", {"status": "COMPLETED"})

    assert response.status_code == 200
    entry = LibraryEntry.objects.get(user=reader, book=book)
    assert (entry.status, entry.last_page) == ("COMPLETED", 4)
    for status in ("PENDING", "READING"):
        assert (
            call(reader_client, "patch", f"/api/library/{book.pk}/", {"status": status}).status_code
            == 200
        )


@pytest.mark.parametrize("bad", ["DONE", "reading", "", None, 3])
def test_other_status_values_are_rejected(reader_client: APIClient, bad: object) -> None:
    book = make_book()
    _open(reader_client, book)

    response = call(reader_client, "patch", f"/api/library/{book.pk}/", {"status": bad})

    assert response.status_code == 400


def test_removing_a_book_deletes_only_that_readers_data(client: APIClient, reader: User) -> None:
    book = make_book()
    other = User.objects.create_user("o@example.test", "O", "correct-horse-battery")
    for user in (reader, other):
        LibraryEntry.objects.create(user=user, book=book)
        Bookmark.objects.create(user=user, book=book, page=1)
        Rating.objects.create(user=user, book=book, value=4)
    login(client, reader)

    response = call(client, "delete", f"/api/library/{book.pk}/")

    assert response.status_code == 204
    assert not LibraryEntry.objects.filter(user=reader).exists()
    assert not Bookmark.objects.filter(user=reader).exists()
    assert not Rating.objects.filter(user=reader).exists()
    assert LibraryEntry.objects.filter(user=other).count() == 1
    assert Bookmark.objects.filter(user=other).count() == 1
    assert Rating.objects.filter(user=other).count() == 1
    assert Book.objects.filter(pk=book.pk).exists()


def test_someone_elses_entry_is_not_found(client: APIClient, reader: User) -> None:
    book = make_book()
    other = User.objects.create_user("o@example.test", "O", "correct-horse-battery")
    LibraryEntry.objects.create(user=other, book=book)
    login(client, reader)

    assert (
        call(client, "patch", f"/api/library/{book.pk}/", {"status": "READING"}).status_code == 404
    )
    assert call(client, "delete", f"/api/library/{book.pk}/").status_code == 404
    assert LibraryEntry.objects.get(user=other).status == "PENDING"


def test_an_unopened_entry_stays_at_zero_percent_even_if_marked_completed(
    reader_client: APIClient, reader: User
) -> None:
    book = make_book()
    LibraryEntry.objects.create(user=reader, book=book)

    call(reader_client, "patch", f"/api/library/{book.pk}/", {"status": "COMPLETED"})

    assert reader_client.get("/api/library/").json()[0]["percent"] == 0


def test_a_45_of_200_page_book_shows_22_percent(reader_client: APIClient) -> None:
    book = make_book(pages=200)
    _open(reader_client, book)

    body = _turn(reader_client, book, 45)

    assert body["percent"] == 22
    assert reader_client.get("/api/library/").json()[0]["percent"] == 22


# --- Admins and visitors -------------------------------------------------------------------


def test_admins_cannot_use_reader_features(client: APIClient, admin: User) -> None:
    book = make_book()
    login(client, admin)

    assert client.get("/api/library/").status_code == 403
    assert call(client, "post", "/api/library/", {"book_id": book.pk}).status_code == 403
    assert call(client, "post", f"/api/books/{book.pk}/open/").status_code == 403
    assert call(client, "put", f"/api/library/{book.pk}/progress/", {"page": 1}).status_code == 403
    assert not LibraryEntry.objects.exists()


def test_visitors_get_401(client: APIClient) -> None:
    assert client.get("/api/library/").status_code == 401
