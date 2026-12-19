from typing import Any

from rest_framework import serializers

from catalog.serializers import ChapterSerializer
from reading.models import LibraryEntry


class LibraryItemSerializer(serializers.Serializer[Any]):
    book_id = serializers.IntegerField()
    title = serializers.CharField()
    author = serializers.CharField()
    category = serializers.CharField()
    cover_url = serializers.CharField(allow_blank=True)
    page_count = serializers.IntegerField()
    status = serializers.ChoiceField(choices=LibraryEntry.Status.choices)
    last_page = serializers.IntegerField()
    percent = serializers.IntegerField()
    updated_at = serializers.DateTimeField()


class AddToLibrarySerializer(serializers.Serializer[Any]):
    book_id = serializers.IntegerField(min_value=1)


class StatusSerializer(serializers.Serializer[Any]):
    status = serializers.ChoiceField(choices=LibraryEntry.Status.choices)


class ProgressInputSerializer(serializers.Serializer[Any]):
    page = serializers.IntegerField(min_value=1)


class ProgressSerializer(serializers.Serializer[Any]):
    last_page = serializers.IntegerField()
    page_count = serializers.IntegerField()
    status = serializers.ChoiceField(choices=LibraryEntry.Status.choices)
    percent = serializers.IntegerField()


class OpenBookSerializer(serializers.Serializer[Any]):
    book_id = serializers.IntegerField()
    title = serializers.CharField()
    author = serializers.CharField()
    page_count = serializers.IntegerField()
    last_page = serializers.IntegerField()
    status = serializers.ChoiceField(choices=LibraryEntry.Status.choices)
    percent = serializers.IntegerField()
    chapters = ChapterSerializer(many=True)
    bookmarked_pages = serializers.ListField(child=serializers.IntegerField())
