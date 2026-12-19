from typing import Any

import pytest
from rest_framework.test import APIClient

from accounts.models import User
from catalog.models import Book, Page
from catalog.tests.helpers import book_payload, call, login, make_book
from engagement.models import Bookmark, Rating
from reading.models import LibraryEntry, ReadingEvent

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_client(client: APIClient, admin: User) -> APIClient:
    login(client, admin)
    return client


def test_admin_creates_a_book_with_pages_and_it_reaches_the_catalog(
    admin_client: APIClient,
) -> None:
    response = call(admin_client, "post", "/api/admin/books/", book_payload(page_total=3))

    assert response.status_code == 201
    body = response.json()
    assert [p["number"] for p in body["pages"]] == [1, 2, 3]
    assert body["pages"][0]["chapter_title"] == "Chapter 1"
    listing = admin_client.get("/api/admin/books/").json()
    assert listing["count"] == 1
    assert listing["results"][0]["page_count"] == 3
    assert Page.objects.filter(book_id=body["id"]).count() == 3


def test_reader_sees_a_created_book_in_the_catalog(
    client: APIClient, admin: User, reader: User
) -> None:
    login(client, admin)
    call(client, "post", "/api/admin/books/", book_payload())
    client.logout()
    login(client, reader)

    listing = client.get("/api/books/").json()

    assert [b["title"] for b in listing["results"]] == ["Created Book"]


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"title": ""}, "title"),
        ({"author": ""}, "author"),
        ({"category": ""}, "category"),
        ({"title": "x" * 201}, "title"),
        ({"pages": []}, "pages"),
        ({"pages": [{"text": "   "}]}, "pages"),
        ({"pages": [{"text": "x" * 10_001}]}, "pages"),
        ({"cover_url": "javascript:alert(1)"}, "cover_url"),
        ({"cover_url": "ftp://example.test/a.png"}, "cover_url"),
        ({"cover_url": "not a url"}, "cover_url"),
    ],
)
def test_invalid_books_are_rejected_and_nothing_is_created(
    admin_client: APIClient, change: dict[str, Any], field: str
) -> None:
    response = call(admin_client, "post", "/api/admin/books/", book_payload(**change))

    assert response.status_code == 400
    assert field in response.json()["error"]["fields"]
    assert Book.objects.count() == 0


def test_too_many_pages_and_too_much_text_are_rejected(admin_client: APIClient) -> None:
    many = book_payload(page_total=1)
    many["pages"] = [{"text": "p"}] * 501
    too_long = book_payload(page_total=1)
    too_long["pages"] = [{"text": "x" * 9_000}] * 120

    assert call(admin_client, "post", "/api/admin/books/", many).status_code == 400
    response = call(admin_client, "post", "/api/admin/books/", too_long)
    assert response.status_code == 400
    assert "too long" in response.json()["error"]["fields"]["pages"][0]
    assert Book.objects.count() == 0


def test_cover_url_is_optional(admin_client: APIClient) -> None:
    payload = book_payload()
    del payload["cover_url"]

    assert call(admin_client, "post", "/api/admin/books/", payload).status_code == 201


def test_html_in_book_text_is_stored_and_returned_as_plain_text(admin_client: APIClient) -> None:
    payload = book_payload(title="<script>alert(1)</script>")
    payload["pages"] = [{"text": "<img src=x onerror=alert(1)>"}]

    body = call(admin_client, "post", "/api/admin/books/", payload).json()

    assert body["title"] == "<script>alert(1)</script>"
    assert body["pages"][0]["text"] == "<img src=x onerror=alert(1)>"


def test_update_replaces_fields_and_pages_and_drops_bookmarks_past_the_end(
    admin_client: APIClient, reader: User
) -> None:
    book = make_book(pages=5)
    LibraryEntry.objects.create(user=reader, book=book)
    Bookmark.objects.create(user=reader, book=book, page=2)
    Bookmark.objects.create(user=reader, book=book, page=5)

    response = call(
        admin_client,
        "put",
        f"/api/admin/books/{book.pk}/",
        book_payload(page_total=3, title="Renamed"),
    )

    assert response.status_code == 200
    book.refresh_from_db()
    assert book.title == "Renamed"
    assert book.pages.count() == 3
    assert list(Bookmark.objects.filter(book=book).values_list("page", flat=True)) == [2]


def test_update_of_an_unknown_book_is_404(admin_client: APIClient) -> None:
    response = call(admin_client, "put", "/api/admin/books/999999/", book_payload())

    assert response.status_code == 404


def test_deleting_a_book_removes_everything_that_depends_on_it(
    admin_client: APIClient, reader: User
) -> None:
    book = make_book(pages=2)
    other = make_book(title="Untouched")
    for b in (book, other):
        LibraryEntry.objects.create(user=reader, book=b)
        Bookmark.objects.create(user=reader, book=b, page=1)
        Rating.objects.create(user=reader, book=b, value=4)
        ReadingEvent.objects.create(user=reader, book=b, page=1)

    response = call(admin_client, "delete", f"/api/admin/books/{book.pk}/")

    assert response.status_code == 204
    assert not Book.objects.filter(pk=book.pk).exists()
    for model in (Page, LibraryEntry, Bookmark, Rating, ReadingEvent):
        assert not model.objects.filter(book_id=book.pk).exists(), model
    assert LibraryEntry.objects.filter(book=other).count() == 1
    assert Page.objects.filter(book=other).count() == 3


def test_admin_search_and_filter_treat_text_literally(admin_client: APIClient) -> None:
    make_book(title="100% Pure", category="Health")
    make_book(title="Plain Title", author="Under_score", category="Health")
    make_book(title="Other", category="Fiction")

    def titles(query: str) -> list[str]:
        response = admin_client.get("/api/admin/books/", {"q": query} if query else {})
        assert response.status_code == 200
        return [b["title"] for b in response.json()["results"]]

    assert titles("%") == ["100% Pure"]
    assert titles("_") == ["Plain Title"]
    assert titles("' OR 1=1 --") == []
    assert titles("<script>") == []
    assert titles("pure") == ["100% Pure"]
    both = admin_client.get("/api/admin/books/", {"q": "title", "category": "Health"}).json()
    assert [b["title"] for b in both["results"]] == ["Plain Title"]


def test_admin_list_is_paginated_with_a_capped_page_size(admin_client: APIClient) -> None:
    for n in range(55):
        Book.objects.create(title=f"Book {n:02d}", author="A", category="C")

    body = admin_client.get("/api/admin/books/", {"page_size": 500}).json()

    assert body["page_size"] == 50
    assert len(body["results"]) == 50
    assert body["count"] == 55
    assert body["total_pages"] == 2


def test_readers_and_visitors_cannot_manage_books(client: APIClient, reader: User) -> None:
    book = make_book()
    assert client.get("/api/admin/books/").status_code == 401
    login(client, reader)

    assert client.get("/api/admin/books/").status_code == 403
    assert call(client, "post", "/api/admin/books/", book_payload()).status_code == 403
    assert call(client, "put", f"/api/admin/books/{book.pk}/", book_payload()).status_code == 403
    assert call(client, "delete", f"/api/admin/books/{book.pk}/").status_code == 403
    assert Book.objects.filter(pk=book.pk, title=book.title).exists()
