from typing import ClassVar

from django.db import models

MAX_PAGES_PER_BOOK = 500
MAX_CHARS_PER_PAGE = 10_000
MAX_CHARS_PER_BOOK = 1_000_000
MAX_CHARS_DESCRIPTION = 1_000


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=120)
    category = models.CharField(max_length=60, db_index=True)
    cover_url = models.CharField(max_length=500, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    description = models.TextField(max_length=MAX_CHARS_DESCRIPTION, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["title", "id"]

    def __str__(self) -> str:
        return self.title


class Page(models.Model):
    """One page of a book's text. Pages are numbered 1..N without gaps."""

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="pages")
    number = models.PositiveIntegerField()
    chapter_title = models.CharField(max_length=120, blank=True)
    text = models.TextField()

    class Meta:
        ordering: ClassVar[list[str]] = ["number"]
        constraints: ClassVar[list[models.BaseConstraint]] = [
            models.UniqueConstraint(fields=["book", "number"], name="page_unique_number_per_book"),
            models.CheckConstraint(condition=models.Q(number__gte=1), name="page_number_positive"),
        ]

    def __str__(self) -> str:
        return f"{self.book_id}:{self.number}"
