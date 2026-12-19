"""Small builders and a CSRF-aware request helper shared by the API tests."""

from typing import Any

from rest_framework.test import APIClient

from accounts.models import User
from accounts.tests.conftest import PASSWORD, csrf_headers, sign_in
from catalog.models import Book, Page


def make_book(
    title: str = "The Test Book",
    author: str = "Ann Author",
    category: str = "Fiction",
    pages: int = 3,
    chapters: dict[int, str] | None = None,
) -> Book:
    book = Book.objects.create(title=title, author=author, category=category)
    Page.objects.bulk_create(
        Page(
            book=book,
            number=n,
            chapter_title=(chapters or {}).get(n, ""),
            text=f"Text of page {n} of {title}.",
        )
        for n in range(1, pages + 1)
    )
    return book


def login(client: APIClient, user: User) -> None:
    sign_in(client, user.email, PASSWORD)


def call(client: APIClient, method: str, path: str, data: dict[str, Any] | None = None) -> Any:
    """Send a request with the CSRF header a browser would send."""
    headers = csrf_headers(client)
    return getattr(client, method)(path, data, **headers)


def book_payload(page_total: int = 3, **overrides: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "title": "Created Book",
        "author": "Ann Author",
        "category": "Science",
        "cover_url": "https://example.test/cover.png",
        "pages": [
            {"chapter_title": f"Chapter {n}" if n == 1 else "", "text": f"Page {n} text."}
            for n in range(1, page_total + 1)
        ],
    }
    payload.update(overrides)
    return payload
