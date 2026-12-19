from typing import Any

from rest_framework import serializers

from reading.serializers import LibraryItemSerializer


class DayPagesSerializer(serializers.Serializer[Any]):
    date = serializers.DateField()
    pages = serializers.IntegerField()


class ReaderDashboardSerializer(serializers.Serializer[Any]):
    completed = serializers.IntegerField()
    in_progress = serializers.IntegerField()
    pending = serializers.IntegerField()
    total_pages_read = serializers.IntegerField()
    streak_days = serializers.IntegerField()
    pages_per_day = DayPagesSerializer(many=True)
    books = LibraryItemSerializer(many=True)


class MostReadSerializer(serializers.Serializer[Any]):
    book_id = serializers.IntegerField()
    title = serializers.CharField()
    readers = serializers.IntegerField()
    page_turns = serializers.IntegerField()


class CategoryCountSerializer(serializers.Serializer[Any]):
    category = serializers.CharField()
    books = serializers.IntegerField()


class AdminDashboardSerializer(serializers.Serializer[Any]):
    total_users = serializers.IntegerField()
    active_users_7d = serializers.IntegerField()
    total_books = serializers.IntegerField()
    books_being_read = serializers.IntegerField()
    most_read = MostReadSerializer(many=True)
    pages_per_day = DayPagesSerializer(many=True)
    completed_books = serializers.IntegerField()
    total_page_turns = serializers.IntegerField()
    purchases = serializers.IntegerField()
    revenue = serializers.DecimalField(max_digits=12, decimal_places=2, coerce_to_string=False)
    categories = CategoryCountSerializer(many=True)
