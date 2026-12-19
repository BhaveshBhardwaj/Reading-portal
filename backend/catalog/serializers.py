from typing import Any

from django.core.validators import URLValidator
from django.db import transaction
from rest_framework import serializers

from catalog.models import (
    MAX_CHARS_DESCRIPTION,
    MAX_CHARS_PER_BOOK,
    MAX_CHARS_PER_PAGE,
    MAX_PAGES_PER_BOOK,
    Book,
    Page,
)
from engagement.models import Bookmark

_web_url = URLValidator(schemes=["http", "https"])


class PageInputSerializer(serializers.Serializer[Any]):
    chapter_title = serializers.CharField(max_length=120, allow_blank=True, required=False)
    text = serializers.CharField(max_length=MAX_CHARS_PER_PAGE, trim_whitespace=False)

    def validate_text(self, value: str) -> str:
        if not value.strip():
            raise serializers.ValidationError("A page cannot be empty.")
        return value


class PageSerializer(serializers.ModelSerializer[Page]):
    class Meta:
        model = Page
        fields = ("number", "chapter_title", "text")
        read_only_fields = fields


class BookWriteSerializer(serializers.Serializer[Any]):
    """Admin input for creating or replacing a book together with its ordered pages."""

    title = serializers.CharField(max_length=200)
    author = serializers.CharField(max_length=120)
    category = serializers.CharField(max_length=60)
    cover_url = serializers.CharField(max_length=500, allow_blank=True, required=False)
    description = serializers.CharField(
        max_length=MAX_CHARS_DESCRIPTION, allow_blank=True, required=False
    )
    price = serializers.DecimalField(
        max_digits=8, decimal_places=2, min_value=0, required=False, coerce_to_string=False
    )
    pages = PageInputSerializer(many=True, allow_empty=False)

    def validate_cover_url(self, value: str) -> str:
        value = value.strip()
        if value and not value.startswith("/covers/"):
            try:
                _web_url(value)
            except Exception as error:
                raise serializers.ValidationError("Enter a valid http or https URL.") from error
        return value

    def validate_pages(self, value: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if len(value) > MAX_PAGES_PER_BOOK:
            raise serializers.ValidationError(
                f"A book can have at most {MAX_PAGES_PER_BOOK} pages."
            )
        if sum(len(page["text"]) for page in value) > MAX_CHARS_PER_BOOK:
            raise serializers.ValidationError(
                f"The book is too long. The limit is {MAX_CHARS_PER_BOOK:,} characters in total."
            )
        return value

    @transaction.atomic
    def create(self, validated_data: dict[str, Any]) -> Book:
        pages = validated_data.pop("pages")
        book = Book.objects.create(**validated_data)
        _replace_pages(book, pages)
        return book

    @transaction.atomic
    def update(self, instance: Book, validated_data: dict[str, Any]) -> Book:
        pages = validated_data.pop("pages")
        validated_data.setdefault("cover_url", "")
        validated_data.setdefault("description", "")
        validated_data.setdefault("price", 0)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        _replace_pages(instance, pages)
        # A bookmark on a page that no longer exists would point nowhere (BR-04).
        Bookmark.objects.filter(book=instance, page__gt=len(pages)).delete()
        return instance


def _replace_pages(book: Book, pages: list[dict[str, Any]]) -> None:
    book.pages.all().delete()
    Page.objects.bulk_create(
        Page(
            book=book,
            number=number,
            chapter_title=page.get("chapter_title", "").strip(),
            text=page["text"],
        )
        for number, page in enumerate(pages, start=1)
    )


class AdminBookListSerializer(serializers.ModelSerializer[Book]):
    page_count = serializers.IntegerField(read_only=True)
    price = serializers.DecimalField(
        max_digits=8, decimal_places=2, coerce_to_string=False, read_only=True
    )

    class Meta:
        model = Book
        fields = (
            "id",
            "title",
            "author",
            "category",
            "cover_url",
            "price",
            "page_count",
            "updated_at",
        )
        read_only_fields = fields


class AdminBookDetailSerializer(serializers.ModelSerializer[Book]):
    pages = PageSerializer(many=True, read_only=True)
    price = serializers.DecimalField(
        max_digits=8, decimal_places=2, coerce_to_string=False, read_only=True
    )

    class Meta:
        model = Book
        fields = (
            "id",
            "title",
            "author",
            "category",
            "cover_url",
            "description",
            "price",
            "pages",
            "updated_at",
        )
        read_only_fields = fields


class BookSummarySerializer(serializers.ModelSerializer[Book]):
    """What the catalog shows for each book. The extra fields come from ``with_stats``."""

    page_count = serializers.IntegerField(read_only=True)
    rating_avg = serializers.FloatField(read_only=True, allow_null=True)
    rating_count = serializers.IntegerField(read_only=True)
    in_library = serializers.BooleanField(read_only=True)
    can_read = serializers.BooleanField(read_only=True)
    price = serializers.DecimalField(
        max_digits=8, decimal_places=2, coerce_to_string=False, read_only=True
    )

    class Meta:
        model = Book
        fields = (
            "id",
            "title",
            "author",
            "category",
            "cover_url",
            "page_count",
            "rating_avg",
            "rating_count",
            "in_library",
            "can_read",
            "price",
        )
        read_only_fields = fields


class ChapterSerializer(serializers.Serializer[Any]):
    title = serializers.CharField()
    page = serializers.IntegerField()


class ReaderPageSerializer(serializers.Serializer[Any]):
    number = serializers.IntegerField()
    page_count = serializers.IntegerField()
    chapter_title = serializers.CharField(allow_blank=True)
    text = serializers.CharField()


class CategoryListSerializer(serializers.Serializer[Any]):
    categories = serializers.ListField(child=serializers.CharField())


class CatalogQuerySerializer(serializers.Serializer[Any]):
    """Validates the catalog's query string so odd input gets a clear 400, not a crash."""

    q = serializers.CharField(max_length=100, required=False, allow_blank=True)
    category = serializers.CharField(max_length=60, required=False, allow_blank=True)
    sort = serializers.ChoiceField(
        choices=["title", "rating", "newest", "shortest", "longest"], required=False
    )
