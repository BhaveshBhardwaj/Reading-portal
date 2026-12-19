from typing import ClassVar

from django.conf import settings
from django.db import models
from django.utils import timezone


class LibraryEntry(models.Model):
    """A book in a Reader's library, with where they are in it (BR-02, BR-03, BR-04)."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        READING = "READING", "Reading"
        COMPLETED = "COMPLETED", "Completed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="library_entries"
    )
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE, related_name="entries")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    last_page = models.PositiveIntegerField(default=1)
    furthest_page = models.PositiveIntegerField(default=0)
    added_at = models.DateTimeField(default=timezone.now)
    first_opened_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["-updated_at", "-id"]
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["user", "book"], name="library_one_entry_per_book"),
            models.CheckConstraint(
                condition=models.Q(status__in=["PENDING", "READING", "COMPLETED"]),
                name="library_status_valid",
            ),
            models.CheckConstraint(condition=models.Q(last_page__gte=1), name="library_page_min"),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} / {self.book_id} ({self.status})"


class ReadingEvent(models.Model):
    """One page turn. The source for "active users" and "pages per day" (BR-07)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reading_events"
    )
    book = models.ForeignKey("catalog.Book", on_delete=models.CASCADE, related_name="events")
    page = models.PositiveIntegerField()
    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["-occurred_at", "-id"]

    def __str__(self) -> str:
        return f"{self.user_id} page {self.page} of {self.book_id}"
