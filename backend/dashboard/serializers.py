from typing import Any

from rest_framework import serializers

from reading.serializers import LibraryItemSerializer


class ReaderDashboardSerializer(serializers.Serializer[Any]):
    completed = serializers.IntegerField()
    in_progress = serializers.IntegerField()
    pending = serializers.IntegerField()
    total_pages_read = serializers.IntegerField()
    books = LibraryItemSerializer(many=True)


class MostReadSerializer(serializers.Serializer[Any]):
    book_id = serializers.IntegerField()
    title = serializers.CharField()
    readers = serializers.IntegerField()
    page_turns = serializers.IntegerField()


class DayPagesSerializer(serializers.Serializer[Any]):
    date = serializers.DateField()
    pages = serializers.IntegerField()


class AdminDashboardSerializer(serializers.Serializer[Any]):
    total_users = serializers.IntegerField()
    active_users_7d = serializers.IntegerField()
    total_books = serializers.IntegerField()
    books_being_read = serializers.IntegerField()
    most_read = MostReadSerializer(many=True)
    pages_per_day = DayPagesSerializer(many=True)
