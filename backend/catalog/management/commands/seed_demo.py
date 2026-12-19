"""Fill a database with demo data: 3 Readers, 7 books and two weeks of reading history.

Run it on an empty development database only. The Readers' password comes from the
``DEMO_PASSWORD`` environment variable; nothing is invented or printed. The six books are public-domain
texts from Project Gutenberg, split into pages (see ``demo_data``).
"""

import json
import os
import random
from datetime import timedelta
from pathlib import Path
from typing import Any

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from catalog.models import Book, Page
from engagement.models import Bookmark, Purchase, Rating
from reading.models import LibraryEntry, ReadingEvent

DATA = Path(__file__).resolve().parents[2] / "demo_data" / "books.json"
PRICES = {
    "alice": 0,
    "sherlock": 199,
    "pride": 149,
    "frankenstein": 99,
    "timemachine": 0,
    "dracula": 249,
}
DESCRIPTIONS = {
    "alice": "Bored on a riverbank, Alice follows a waistcoated rabbit down a hole and into a world where size, time and logic keep changing. Carroll's 1865 story is a comic, strange and endlessly quotable journey.",
    "sherlock": "Twelve cases from London's most famous consulting detective, narrated by his friend Dr Watson. Disguises, puzzles and sharp deductions, from a royal scandal to a gang of red-headed men.",
    "pride": "Elizabeth Bennet, quick-witted and proud of her own judgement, meets the wealthy and reserved Mr Darcy. Austen's 1813 comedy of manners about money, family and first impressions.",
    "frankenstein": "A young scientist gives life to a creature he then abandons. Shelley's 1818 novel asks what creators owe to what they make, told through letters and confessions.",
    "timemachine": "A Victorian inventor travels hundreds of thousands of years forward and finds a gentle people above ground and something darker below. Wells's 1895 novel launched time-travel fiction.",
    "dracula": "Told through diaries, letters and newspaper cuttings, Stoker's 1897 novel follows a solicitor's journey to Transylvania and the friends who stand against the Count in England.",
}
READERS = [("Asha Demo", "asha"), ("Ben Demo", "ben"), ("Chloe Demo", "chloe")]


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
        for item in json.loads(DATA.read_text(encoding="utf-8")):
            book = Book.objects.create(
                title=item["title"],
                author=item["author"],
                category=item["category"],
                cover_url=f"/covers/{item['key']}.svg",
                description=DESCRIPTIONS[item["key"]],
                price=PRICES[item["key"]],
            )
            Page.objects.bulk_create(
                Page(book=book, number=n, chapter_title=p["chapter_title"], text=p["text"])
                for n, p in enumerate(item["pages"], start=1)
            )
            books.append(book)

        now = timezone.now()
        for index, (name, handle) in enumerate(READERS):
            reader = User.objects.create_user(f"{handle}@demo.example", name, password)
            for position, book in enumerate(books[: 3 + index]):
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
                if book.price > 0:
                    Purchase.objects.create(user=reader, book=book, price_paid=book.price)
                ReadingEvent.objects.bulk_create(
                    ReadingEvent(
                        user=reader,
                        book=book,
                        page=turn,
                        occurred_at=now
                        - timedelta(days=rng.randint(0, 13), hours=rng.randint(0, 20)),
                    )
                    for turn in range(max(1, last - 39), last + 1)  # the latest 40 page turns
                )
                if position == 1:
                    Rating.objects.create(user=reader, book=book, value=3 + (index + position) % 3)
                    Bookmark.objects.create(
                        user=reader, book=book, page=1, note="Come back to this"
                    )
        self.stdout.write("Demo data created: 3 Readers, 6 books, two weeks of history.")
