from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.db.models import Count, Q, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.current import signed_in_user
from accounts.models import User
from accounts.permissions import IsAdminRole, IsReader
from catalog.models import Book
from catalog.queries import page_count_subquery
from common.serializers import ErrorResponseSerializer
from dashboard.serializers import AdminDashboardSerializer, ReaderDashboardSerializer
from engagement.models import Purchase
from reading.models import LibraryEntry, ReadingEvent
from reading.progress import library_item

ERRORS = {
    401: ErrorResponseSerializer,
    403: ErrorResponseSerializer,
}
DAY_ZONE = ZoneInfo("Asia/Kolkata")
ACTIVE_WINDOW = timedelta(days=7)
MOST_READ_LIMIT = 5
CHART_DAYS = 7


def _streak(user: User, now_utc: datetime) -> int:
    """Consecutive days with at least one page turn, counting back from today (or yesterday)."""
    today = now_utc.astimezone(DAY_ZONE).date()
    since = datetime.combine(today - timedelta(days=60), time.min, tzinfo=DAY_ZONE)
    days = set(
        ReadingEvent.objects.filter(user=user, occurred_at__gte=since)
        .annotate(day=TruncDate("occurred_at", tzinfo=DAY_ZONE))
        .values_list("day", flat=True)
    )
    cursor = today if today in days else today - timedelta(days=1)
    streak = 0
    while cursor in days:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


class ReaderDashboardView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="dashboard_reader",
        responses={200: ReaderDashboardSerializer, **ERRORS},
    )
    def get(self, request: Request) -> Response:
        user = signed_in_user(request)
        entries = (
            LibraryEntry.objects.filter(user=user)
            .select_related("book")
            .annotate(page_count=page_count_subquery())
            .order_by("book__title", "book_id")
        )
        books = []
        pages_read = 0
        counts = {status: 0 for status in LibraryEntry.Status.values}
        for entry in entries:
            page_count = int(getattr(entry, "page_count", 0) or 0)
            counts[entry.status] += 1
            # Furthest page reached per book, capped if the book later got shorter (BR-06).
            pages_read += min(entry.furthest_page, page_count)
            books.append(library_item(entry, page_count))
        now = timezone.now()
        days = _pages_per_day(now, user)
        body = {
            "streak_days": _streak(user, now),
            "pages_per_day": days,
            "completed": counts[LibraryEntry.Status.COMPLETED],
            "in_progress": counts[LibraryEntry.Status.READING],
            "pending": counts[LibraryEntry.Status.PENDING],
            "total_pages_read": pages_read,
            "books": books,
        }
        return Response(ReaderDashboardSerializer(body).data)


def _pages_per_day(now_utc: datetime, user: User | None = None) -> list[dict[str, object]]:
    today = now_utc.astimezone(DAY_ZONE).date()
    first = today - timedelta(days=CHART_DAYS - 1)
    start = datetime.combine(first, time.min, tzinfo=DAY_ZONE)
    events = ReadingEvent.objects.filter(occurred_at__gte=start)
    if user is not None:
        events = events.filter(user=user)
    rows = (
        events.annotate(day=TruncDate("occurred_at", tzinfo=DAY_ZONE))
        .values("day")
        .annotate(pages=Count("pk"))
    )
    by_day = {row["day"]: row["pages"] for row in rows}
    return [
        {"date": day, "pages": by_day.get(day, 0)}
        for day in (first + timedelta(days=i) for i in range(CHART_DAYS))
    ]


class AdminDashboardView(APIView):
    permission_classes = (IsAdminRole,)

    @extend_schema(
        operation_id="dashboard_admin",
        responses={200: AdminDashboardSerializer, **ERRORS},
    )
    def get(self, request: Request) -> Response:
        now = timezone.now()
        most_read = (
            Book.objects.annotate(
                readers=Count(
                    "entries", filter=Q(entries__first_opened_at__isnull=False), distinct=True
                ),
                page_turns=Count("events", distinct=True),
            )
            .filter(readers__gt=0)
            .order_by("-readers", "-page_turns", "title", "id")[:MOST_READ_LIMIT]
        )
        body = {
            "total_users": User.objects.count(),
            "active_users_7d": ReadingEvent.objects.filter(occurred_at__gte=now - ACTIVE_WINDOW)
            .values("user")
            .distinct()
            .count(),
            "total_books": Book.objects.count(),
            "books_being_read": LibraryEntry.objects.filter(status=LibraryEntry.Status.READING)
            .values("book")
            .distinct()
            .count(),
            "most_read": [
                {
                    "book_id": b.pk,
                    "title": b.title,
                    "readers": getattr(b, "readers", 0),
                    "page_turns": getattr(b, "page_turns", 0),
                }
                for b in most_read
            ],
            "pages_per_day": _pages_per_day(now),
            "completed_books": LibraryEntry.objects.filter(
                status=LibraryEntry.Status.COMPLETED
            ).count(),
            "total_page_turns": ReadingEvent.objects.count(),
            "purchases": Purchase.objects.count(),
            "revenue": Purchase.objects.aggregate(total=Sum("price_paid"))["total"] or 0,
            "categories": list(
                Book.objects.values("category")
                .annotate(books=Count("pk"))
                .order_by("-books", "category")
                .values("category", "books")
            ),
        }
        return Response(AdminDashboardSerializer(body).data)
