from datetime import timedelta

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import User
from catalog.tests.helpers import login, make_book
from reading.models import LibraryEntry, ReadingEvent

pytestmark = pytest.mark.django_db


def _reader(n: int) -> User:
    return User.objects.create_user(f"r{n}@example.test", f"Reader {n}", "correct-horse-battery")


def _event(user: User, book, days_ago: float, page: int = 1) -> None:  # type: ignore[no-untyped-def]
    ReadingEvent.objects.create(
        user=user, book=book, page=page, occurred_at=timezone.now() - timedelta(days=days_ago)
    )


# --- Reader dashboard (FR-031 to FR-033) ---------------------------------------------------


def test_a_new_reader_sees_zeros_and_no_books(client: APIClient, reader: User) -> None:
    login(client, reader)

    body = client.get("/api/dashboard/reader/").json()

    assert (body["completed"], body["in_progress"], body["pending"]) == (0, 0, 0)
    assert (body["total_pages_read"], body["streak_days"], body["books"]) == (0, 0, [])
    assert len(body["pages_per_day"]) == 7


def test_the_reading_streak_counts_consecutive_days(client: APIClient, reader: User) -> None:
    book = make_book()
    for days_ago in (0, 1, 2, 4):  # a gap at 3 days ago ends the streak
        _event(reader, book, days_ago=days_ago + 0.01)
    login(client, reader)

    body = client.get("/api/dashboard/reader/").json()

    assert body["streak_days"] == 3
    assert sum(d["pages"] for d in body["pages_per_day"]) == 4


def test_counts_pages_and_progress_match_known_data(client: APIClient, reader: User) -> None:
    done = make_book(title="Done", pages=10)
    mid = make_book(title="Mid", pages=200)
    waiting = make_book(title="Waiting", pages=5)
    LibraryEntry.objects.create(
        user=reader,
        book=done,
        status="COMPLETED",
        last_page=10,
        furthest_page=10,
        first_opened_at=timezone.now(),
    )
    LibraryEntry.objects.create(
        user=reader,
        book=mid,
        status="READING",
        last_page=45,
        furthest_page=60,
        first_opened_at=timezone.now(),
    )
    LibraryEntry.objects.create(user=reader, book=waiting)
    other = _reader(2)
    LibraryEntry.objects.create(user=other, book=waiting, status="READING", furthest_page=3)
    login(client, reader)

    body = client.get("/api/dashboard/reader/").json()

    assert (body["completed"], body["in_progress"], body["pending"]) == (1, 1, 1)
    assert body["total_pages_read"] == 10 + 60 + 0  # furthest page per book, own entries only
    by_title = {b["title"]: b for b in body["books"]}
    assert by_title["Mid"]["percent"] == 22
    assert by_title["Mid"]["page_count"] == 200
    assert by_title["Done"]["percent"] == 100
    assert by_title["Waiting"]["percent"] == 0
    assert len(body["books"]) == body["completed"] + body["in_progress"] + body["pending"]


def test_furthest_page_is_capped_when_the_book_got_shorter(client: APIClient, reader: User) -> None:
    book = make_book(pages=4)
    LibraryEntry.objects.create(user=reader, book=book, furthest_page=9, last_page=9)
    login(client, reader)

    assert client.get("/api/dashboard/reader/").json()["total_pages_read"] == 4


def test_the_reader_dashboard_is_closed_to_admins_and_visitors(
    client: APIClient, admin: User
) -> None:
    assert client.get("/api/dashboard/reader/").status_code == 401
    login(client, admin)
    assert client.get("/api/dashboard/reader/").status_code == 403


# --- Admin dashboard (FR-034 to FR-036) ----------------------------------------------------


def test_an_empty_system_shows_zeros_and_a_full_week_of_empty_days(
    client: APIClient, admin: User
) -> None:
    login(client, admin)

    body = client.get("/api/dashboard/admin/").json()

    assert body["total_users"] == 1
    assert (body["active_users_7d"], body["total_books"], body["books_being_read"]) == (0, 0, 0)
    assert body["most_read"] == []
    assert len(body["pages_per_day"]) == 7
    assert {d["pages"] for d in body["pages_per_day"]} == {0}


def test_totals_match_direct_counts(client: APIClient, admin: User) -> None:
    for n in range(3):
        _reader(n)
    make_book(title="A")
    make_book(title="B")
    login(client, admin)

    body = client.get("/api/dashboard/admin/").json()

    assert body["total_users"] == User.objects.count() == 4
    assert body["total_books"] == 2


def test_active_users_uses_a_rolling_seven_day_window(client: APIClient, admin: User) -> None:
    book = make_book()
    six, eight, never = _reader(1), _reader(2), _reader(3)
    _event(six, book, days_ago=6)
    _event(eight, book, days_ago=8)
    login(client, admin)

    body = client.get("/api/dashboard/admin/").json()

    assert body["active_users_7d"] == 1
    assert never.pk  # a reader with no page turns is not active


def test_a_user_with_many_page_turns_counts_once(client: APIClient, admin: User) -> None:
    book = make_book()
    user = _reader(1)
    for _ in range(4):
        _event(user, book, days_ago=1)
    login(client, admin)

    assert client.get("/api/dashboard/admin/").json()["active_users_7d"] == 1


def test_books_being_read_counts_distinct_books_with_a_reading_entry(
    client: APIClient, admin: User
) -> None:
    a, b, c = make_book(title="A"), make_book(title="B"), make_book(title="C")
    for n, book in enumerate((a, a, b)):
        LibraryEntry.objects.create(user=_reader(n), book=book, status="READING")
    LibraryEntry.objects.create(user=_reader(9), book=c, status="COMPLETED")
    login(client, admin)

    assert client.get("/api/dashboard/admin/").json()["books_being_read"] == 2


def test_most_read_is_ordered_by_readers_then_page_turns_then_title(
    client: APIClient, admin: User
) -> None:
    popular = make_book(title="Popular")
    tie_a = make_book(title="Alpha")
    tie_b = make_book(title="Beta")
    busy = make_book(title="Busy")
    unopened = make_book(title="Unopened")
    r1, r2, r3 = _reader(1), _reader(2), _reader(3)
    opened = timezone.now()
    for user in (r1, r2, r3):
        LibraryEntry.objects.create(user=user, book=popular, first_opened_at=opened)
    for book in (tie_a, tie_b, busy):
        LibraryEntry.objects.create(user=r1, book=book, first_opened_at=opened)
    LibraryEntry.objects.create(user=r1, book=unopened)  # added, never opened
    for _ in range(3):
        _event(r1, busy, days_ago=1)
    login(client, admin)

    most_read = client.get("/api/dashboard/admin/").json()["most_read"]

    assert [m["title"] for m in most_read] == ["Popular", "Busy", "Alpha", "Beta"]
    assert most_read[0]["readers"] == 3
    assert most_read[1]["page_turns"] == 3


def test_most_read_is_limited_to_five(client: APIClient, admin: User) -> None:
    reader = _reader(1)
    for n in range(8):
        LibraryEntry.objects.create(
            user=reader, book=make_book(title=f"B{n}"), first_opened_at=timezone.now()
        )
    login(client, admin)

    assert len(client.get("/api/dashboard/admin/").json()["most_read"]) == 5


def test_pages_per_day_covers_seven_days_oldest_first_with_correct_counts(
    client: APIClient, admin: User
) -> None:
    book, user = make_book(), _reader(1)
    for _ in range(3):
        _event(user, book, days_ago=0.01)
    _event(user, book, days_ago=2)
    _event(user, book, days_ago=2)
    _event(user, book, days_ago=30)  # outside the chart
    login(client, admin)

    days = client.get("/api/dashboard/admin/").json()["pages_per_day"]

    assert [d["date"] for d in days] == sorted(d["date"] for d in days)
    assert len(days) == 7
    assert days[-1]["pages"] == 3
    assert sum(d["pages"] for d in days) == 5


def test_the_admin_dashboard_is_closed_to_readers_and_visitors(
    client: APIClient, reader: User
) -> None:
    assert client.get("/api/dashboard/admin/").status_code == 401
    login(client, reader)
    assert client.get("/api/dashboard/admin/").status_code == 403


def test_admin_dashboard_has_category_counts(client: APIClient, admin: User) -> None:
    make_book(title="A", category="Art")
    make_book(title="B", category="Art")
    make_book(title="C", category="Zoo")
    login(client, admin)

    body = client.get("/api/dashboard/admin/").json()

    assert body["categories"] == [
        {"category": "Art", "books": 2},
        {"category": "Zoo", "books": 1},
    ]
