from typing import Any

from rest_framework import serializers

from engagement.models import Bookmark


class BookmarkSerializer(serializers.ModelSerializer[Bookmark]):
    book_title = serializers.CharField(source="book.title", read_only=True)

    class Meta:
        model = Bookmark
        fields = ("id", "book_id", "book_title", "page", "note", "created_at")
        read_only_fields = fields


class BookmarkCreateSerializer(serializers.Serializer[Any]):
    book_id = serializers.IntegerField(min_value=1)
    page = serializers.IntegerField(min_value=1)
    note = serializers.CharField(max_length=500, allow_blank=True, required=False)


class BookmarkUpdateSerializer(serializers.Serializer[Any]):
    note = serializers.CharField(max_length=500, allow_blank=True)


class PurchaseSerializer(serializers.Serializer[Any]):
    owned = serializers.BooleanField()
    price_paid = serializers.DecimalField(max_digits=8, decimal_places=2, coerce_to_string=False)


class RatingInputSerializer(serializers.Serializer[Any]):
    # IntegerField accepts "4" and 4.0 but not 3.5, 0, 6 or text once bounded.
    value = serializers.IntegerField(min_value=1, max_value=5)


class RatingSummarySerializer(serializers.Serializer[Any]):
    my_rating = serializers.IntegerField()
    rating_avg = serializers.FloatField()
    rating_count = serializers.IntegerField()
