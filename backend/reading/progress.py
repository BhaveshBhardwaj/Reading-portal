"""The reading rules in one place: opening, turning pages, status and percentage.

BR-03 (status), BR-04 (saved page vs shrunk book), BR-05 (percent), BR-14 (open adds to library).
"""

from typing import Any

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError

from accounts.models import User
from catalog.models import Book
from reading.models import LibraryEntry, ReadingEvent

Status = LibraryEntry.Status


def percent(page: int, page_count: int) -> int:
    """floor(page / pages x 100): page 45 of 200 is 22 (BR-05)."""
    if page_count <= 0:
        return 0
    return min(100, page * 100 // page_count)


def current_page(entry: LibraryEntry, page_count: int) -> int:
    """The saved page, pulled back to the last page if an Admin shortened the book (BR-04)."""
    return max(1, min(entry.last_page, page_count))


def entry_percent(entry: LibraryEntry, page_count: int) -> int:
    if entry.first_opened_at is None:
        return 0
    return percent(current_page(entry, page_count), page_count)


def library_item(entry: LibraryEntry, page_count: int) -> dict[str, Any]:
    book = entry.book
    return {
        "book_id": book.pk,
        "title": book.title,
        "author": book.author,
        "category": book.category,
        "cover_url": book.cover_url,
        "page_count": page_count,
        "status": entry.status,
        "last_page": current_page(entry, page_count),
        "percent": entry_percent(entry, page_count),
        "updated_at": entry.updated_at,
    }


@transaction.atomic
def open_book(user: User, book: Book) -> tuple[LibraryEntry, int]:
    """Open a book for reading: add it to the library if needed and mark it Reading."""
    page_count = book.pages.count()
    entry, created = LibraryEntry.objects.select_for_update().get_or_create(user=user, book=book)
    was_pending = created or entry.status == Status.PENDING
    now = timezone.now()
    if entry.first_opened_at is None:
        entry.first_opened_at = now
    entry.last_page = current_page(entry, page_count)
    entry.furthest_page = max(entry.furthest_page, entry.last_page)
    if was_pending:
        # A one-page book is finished the moment it is shown (BR-03, "exactly 1 page").
        entry.status = Status.COMPLETED if entry.last_page == page_count else Status.READING
    entry.save()
    return entry, page_count


@transaction.atomic
def record_progress(user: User, book: Book, page: int) -> tuple[LibraryEntry, int]:
    """Save the page the Reader has turned to. The last write wins (two devices, no error)."""
    page_count = book.pages.count()
    if not 1 <= page <= page_count:
        raise ValidationError({"page": [f"Choose a page from 1 to {page_count}."]})
    try:
        entry = LibraryEntry.objects.select_for_update().get(user=user, book=book)
    except LibraryEntry.DoesNotExist as error:
        raise NotFound("Open the book first.") from error
    entry.last_page = page
    entry.furthest_page = max(entry.furthest_page, page)
    if entry.first_opened_at is None:
        entry.first_opened_at = timezone.now()
    if page == page_count:
        entry.status = Status.COMPLETED
    elif entry.status == Status.PENDING:
        entry.status = Status.READING
    entry.save()
    ReadingEvent.objects.create(user=user, book=book, page=page)
    return entry, page_count
