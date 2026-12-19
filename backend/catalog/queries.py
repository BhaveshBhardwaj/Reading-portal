from django.db.models import (
    Avg,
    BooleanField,
    Case,
    Count,
    DecimalField,
    Exists,
    IntegerField,
    OuterRef,
    QuerySet,
    Subquery,
    Value,
    When,
)
from django.db.models.functions import Coalesce, Round

from accounts.models import User
from catalog.models import Book, Page
from engagement.models import Purchase, Rating
from reading.models import LibraryEntry


def with_stats(queryset: QuerySet[Book]) -> QuerySet[Book]:
    """Adds ``page_count``, ``rating_avg`` and ``rating_count`` using subqueries.

    Subqueries (not joins) keep the counts exact: a join across pages and ratings would
    multiply the rows and inflate the rating count.
    """
    page_count = (
        Page.objects.filter(book=OuterRef("pk"))
        .order_by()
        .values("book")
        .annotate(total=Count("pk"))
        .values("total")
    )
    rating_stats = Rating.objects.filter(book=OuterRef("pk")).order_by().values("book")
    rating_count = rating_stats.annotate(total=Count("pk")).values("total")
    rating_avg = rating_stats.annotate(mean=Avg("value")).values("mean")
    return queryset.annotate(
        page_count=Coalesce(Subquery(page_count, output_field=IntegerField()), 0),
        rating_count=Coalesce(Subquery(rating_count, output_field=IntegerField()), 0),
        rating_avg=Round(
            Subquery(rating_avg, output_field=DecimalField(max_digits=4, decimal_places=2)), 1
        ),
    )


def with_library_flag(queryset: QuerySet[Book], user: User) -> QuerySet[Book]:
    """Adds ``in_library``: whether ``user`` has this book in their library."""
    return queryset.annotate(
        in_library=Exists(LibraryEntry.objects.filter(book=OuterRef("pk"), user=user)),
        can_read=Case(
            When(price=0, then=Value(True)),
            default=Exists(Purchase.objects.filter(book=OuterRef("pk"), user=user)),
            output_field=BooleanField(),
        ),
    )


def page_count_subquery() -> Subquery:
    """The number of pages of the book that ``OuterRef("book")`` points at (for library rows)."""
    return Subquery(
        Page.objects.filter(book=OuterRef("book"))
        .order_by()
        .values("book")
        .annotate(total=Count("pk"))
        .values("total"),
        output_field=IntegerField(),
    )
