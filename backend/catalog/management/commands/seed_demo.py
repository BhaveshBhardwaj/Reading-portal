"""Fill a database with demo data: 3 Readers, 7 books and two weeks of reading history.

Run it on an empty development database only. The Readers' password comes from the
``DEMO_PASSWORD`` environment variable; nothing is invented or printed. All text is original
placeholder prose written for this demo.
"""

import os
import random
from datetime import timedelta
from typing import Any

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from catalog.models import Book, Page
from engagement.models import Bookmark, Rating
from reading.models import LibraryEntry, ReadingEvent

BOOKS = [
    ("The Lighthouse Keeper's Almanac", "Maren Ostrander", "Fiction", 12),
    ("Small Engines, Big Ideas", "Tobias Reyes", "Technology", 10),
    ("A Field Guide to Quiet Places", "Ilse Brandt", "Nature", 8),
    ("Ledger of Lost Afternoons", "Priya Venkatesan", "Fiction", 15),
    ("Cooking With Four Ingredients", "Joaquin Mele", "Food", 6),
    ("The Patient Mathematician", "Edda Lindqvist", "Science", 9),
    ("One Page Short Story", "Noor Hassan", "Fiction", 1),
]
READERS = [("Asha Demo", "asha"), ("Ben Demo", "ben"), ("Chloe Demo", "chloe")]
SENTENCES = [
    "The morning arrived slowly, as if it were unsure it was wanted.",
    "She counted the steps again, and again they came out different.",
    "Nothing in the notebook explained the missing page, but everything hinted at it.",
    "A good idea, he said, is mostly patience wearing a clever coat.",
    "The kettle clicked off and the whole house seemed to exhale.",
    "Outside, the wind rehearsed a speech it would never give.",
    "They agreed on the plan, then quietly disagreed about everything in it.",
]


def _page_text(rng: random.Random, number: int) -> str:
    paragraphs = [" ".join(rng.sample(SENTENCES, 4)) for _ in range(2)]
    return f"Page {number}.\n\n" + "\n\n".join(paragraphs)


class Command(BaseCommand):
    help = "Create demo Readers, books and reading history (needs DEMO_PASSWORD)."

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        password = os.environ.get("DEMO_PASSWORD", "")
        if not password:
            raise CommandError("Set DEMO_PASSWORD to the password the demo Readers should use.")
        try:
            password_validation.validate_password(password)
        except ValidationError as error:
            raise CommandError("DEMO_PASSWORD is too weak: " + " ".join(error.messages)) from error
        if Book.objects.exists() or User.objects.filter(email__endswith="@demo.example").exists():
            raise CommandError("The database already has books or demo users; nothing was changed.")

        rng = random.Random(2024)  # noqa: S311 - demo data, not security
        books = []
        for title, author, category, count in BOOKS:
            book = Book.objects.create(title=title, author=author, category=category)
            Page.objects.bulk_create(
                Page(
                    book=book,
                    number=n,
                    chapter_title=f"Chapter {n // 4 + 1}" if count > 3 and n % 4 == 1 else "",
                    text=_page_text(rng, n),
                )
                for n in range(1, count + 1)
            )
            books.append(book)

        now = timezone.now()
        for index, (name, handle) in enumerate(READERS):
            reader = User.objects.create_user(f"{handle}@demo.example", name, password)
            for position, book in enumerate(books[: 3 + index * 2]):
                count = book.pages.count()
                last = max(1, (count * (position + 1)) // (4 + index))
                done = position == 0 and index > 0
                if done:
                    last = count
                LibraryEntry.objects.create(
                    user=reader,
                    book=book,
                    status="COMPLETED" if done else "READING",
                    last_page=last,
                    furthest_page=last,
                    first_opened_at=now - timedelta(days=14),
                )
                for turn in range(1, last + 1):
                    ReadingEvent.objects.create(
                        user=reader,
                        book=book,
                        page=turn,
                        occurred_at=now
                        - timedelta(days=rng.randint(0, 13), hours=rng.randint(0, 20)),
                    )
                if position == 1:
                    Rating.objects.create(user=reader, book=book, value=3 + (index + position) % 3)
                    Bookmark.objects.create(
                        user=reader, book=book, page=1, note="Come back to this"
                    )
        self.stdout.write("Demo data created: 3 Readers, 7 books, two weeks of history.")
