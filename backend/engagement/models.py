from typing import ClassVar

from django.conf import settings
from django.db import models
from django.utils import timezone


class Bookmark(models.Model):
    """A Reader's bookmark on one page of a book, with an optional note (BR-11)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookmarks"
    )
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE, related_name="bookmarks")
    page = models.PositiveIntegerField()
    note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering: ClassVar[list[str]] = ["book_id", "page"]
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "book", "page"], name="bookmark_unique_page"),
            models.CheckConstraint(condition=models.Q(page__gte=1), name="bookmark_page_min"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} bookmark {self.book_id}:{self.page}"


class Purchase(models.Model):
    """A Reader's (demo) purchase of a paid book. No payment is taken anywhere."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="purchases"
    )
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE, related_name="purchases")
    price_paid = models.DecimalField(max_digits=8, decimal_places=2)
    purchased_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "book"], name="purchase_one_per_book"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} bought {self.book_id} for {self.price_paid}"


class Rating(models.Model):
    """One 1 to 5 rating per Reader and book (BR-10)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ratings"
    )
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE, related_name="ratings")
    value = models.PositiveSmallIntegerField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "book"], name="rating_one_per_book"),
            models.CheckConstraint(
                condition=models.Q(value__gte=1, value__lte=5), name="rating_value_1_to_5"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} rated {self.book_id}: {self.value}"
