from typing import Any

from django.db.models import QuerySet
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.generics import get_object_or_404
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.current import signed_in_user
from accounts.models import User
from accounts.permissions import IsReader
from catalog.models import Book, Page
from catalog.queries import page_count_subquery
from common.serializers import ErrorResponseSerializer
from engagement.models import Bookmark
from reading.access import ensure_can_read
from reading.models import LibraryEntry
from reading.progress import (
    current_page,
    entry_percent,
    library_item,
    open_book,
    record_progress,
)
from reading.serializers import (
    AddToLibrarySerializer,
    LibraryItemSerializer,
    OpenBookSerializer,
    ProgressInputSerializer,
    ProgressSerializer,
    StatusSerializer,
)

ERRORS = {
    400: ErrorResponseSerializer,
    401: ErrorResponseSerializer,
    403: ErrorResponseSerializer,
    404: ErrorResponseSerializer,
}


def _reader(request: Request) -> User:
    return signed_in_user(request)


def _own_entries(user: User) -> QuerySet[LibraryEntry]:
    return (
        LibraryEntry.objects.filter(user=user)
        .select_related("book")
        .annotate(page_count=page_count_subquery())
    )


def _entry_response(user: User, book_id: int) -> dict[str, Any]:
    entry = get_object_or_404(_own_entries(user), book_id=book_id)
    return library_item(entry, int(getattr(entry, "page_count", 0) or 0))


class LibraryView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="library_list",
        parameters=[
            OpenApiParameter("status", str, enum=["PENDING", "READING", "COMPLETED"]),
        ],
        responses={200: LibraryItemSerializer(many=True), **ERRORS},
    )
    def get(self, request: Request) -> Response:
        entries = _own_entries(_reader(request))
        wanted = request.query_params.get("status", "")
        if wanted:
            if wanted not in LibraryEntry.Status.values:
                return Response([])
            entries = entries.filter(status=wanted)
        items = [library_item(e, int(getattr(e, "page_count", 0) or 0)) for e in entries]
        return Response(LibraryItemSerializer(items, many=True).data)

    @extend_schema(
        operation_id="library_add",
        request=AddToLibrarySerializer,
        responses={200: LibraryItemSerializer, 201: LibraryItemSerializer, **ERRORS},
    )
    def post(self, request: Request) -> Response:
        user = _reader(request)
        data = AddToLibrarySerializer(data=request.data)
        data.is_valid(raise_exception=True)
        book = get_object_or_404(Book, pk=data.validated_data["book_id"])
        _, created = LibraryEntry.objects.get_or_create(user=user, book=book)
        body = LibraryItemSerializer(_entry_response(user, book.pk)).data
        return Response(body, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class LibraryEntryView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="library_set_status",
        request=StatusSerializer,
        responses={200: LibraryItemSerializer, **ERRORS},
    )
    def patch(self, request: Request, book_id: int) -> Response:
        user = _reader(request)
        data = StatusSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        # A manual change never moves the saved page (BR-03).
        entry = get_object_or_404(LibraryEntry, user=user, book_id=book_id)
        entry.status = data.validated_data["status"]
        entry.save(update_fields=["status", "updated_at"])
        return Response(LibraryItemSerializer(_entry_response(user, book_id)).data)

    @extend_schema(operation_id="library_remove", responses={204: None, **ERRORS})
    def delete(self, request: Request, book_id: int) -> Response:
        user = _reader(request)
        entry = get_object_or_404(LibraryEntry, user=user, book_id=book_id)
        # Removing a book also removes this Reader's bookmarks and rating for it (BR-12).
        Bookmark.objects.filter(user=user, book_id=book_id).delete()
        user.ratings.filter(book_id=book_id).delete()
        entry.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class OpenBookView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="books_open",
        request=None,
        responses={200: OpenBookSerializer, **ERRORS},
    )
    def post(self, request: Request, book_id: int) -> Response:
        user = _reader(request)
        book = get_object_or_404(Book, pk=book_id)
        ensure_can_read(user, book)
        entry, page_count = open_book(user, book)
        chapters = [
            {"title": p.chapter_title, "page": p.number}
            for p in Page.objects.filter(book=book).exclude(chapter_title="")
        ]
        marks = list(Bookmark.objects.filter(user=user, book=book).values_list("page", flat=True))
        body = {
            "book_id": book.pk,
            "title": book.title,
            "author": book.author,
            "page_count": page_count,
            "last_page": current_page(entry, page_count),
            "status": entry.status,
            "percent": entry_percent(entry, page_count),
            "chapters": chapters,
            "bookmarked_pages": marks,
        }
        return Response(OpenBookSerializer(body).data)


class ProgressView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="library_save_progress",
        request=ProgressInputSerializer,
        responses={200: ProgressSerializer, **ERRORS},
    )
    def put(self, request: Request, book_id: int) -> Response:
        user = _reader(request)
        data = ProgressInputSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        book = get_object_or_404(Book, pk=book_id)
        ensure_can_read(user, book)
        entry, page_count = record_progress(user, book, data.validated_data["page"])
        body = {
            "last_page": entry.last_page,
            "page_count": page_count,
            "status": entry.status,
            "percent": entry_percent(entry, page_count),
        }
        return Response(ProgressSerializer(body).data)
