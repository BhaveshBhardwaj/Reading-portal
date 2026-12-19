from django.db import IntegrityError, transaction
from django.db.models import Avg, Count
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import get_object_or_404
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.current import signed_in_user
from accounts.models import User
from accounts.permissions import IsReader
from catalog.models import Book
from common.serializers import ErrorResponseSerializer
from engagement.models import Bookmark, Purchase, Rating
from engagement.serializers import (
    BookmarkCreateSerializer,
    BookmarkSerializer,
    BookmarkUpdateSerializer,
    PurchaseSerializer,
    RatingInputSerializer,
    RatingSummarySerializer,
)
from reading.models import LibraryEntry

ERRORS = {
    400: ErrorResponseSerializer,
    401: ErrorResponseSerializer,
    403: ErrorResponseSerializer,
    404: ErrorResponseSerializer,
}


def _reader(request: Request) -> User:
    return signed_in_user(request)


def _require_in_library(user: User, book: Book) -> None:
    if not LibraryEntry.objects.filter(user=user, book=book).exists():
        raise ValidationError({"book_id": ["Add this book to your library first."]})


class BookmarkListView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="bookmarks_list",
        parameters=[OpenApiParameter("book_id", int, description="Only this book's bookmarks.")],
        responses={200: BookmarkSerializer(many=True), **ERRORS},
    )
    def get(self, request: Request) -> Response:
        marks = Bookmark.objects.filter(user=_reader(request)).select_related("book")
        book_id = request.query_params.get("book_id", "")
        if book_id.isdecimal():
            marks = marks.filter(book_id=int(book_id))
        return Response(BookmarkSerializer(marks, many=True).data)

    @extend_schema(
        operation_id="bookmarks_create",
        request=BookmarkCreateSerializer,
        responses={201: BookmarkSerializer, **ERRORS},
    )
    def post(self, request: Request) -> Response:
        user = _reader(request)
        data = BookmarkCreateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        book = get_object_or_404(Book, pk=data.validated_data["book_id"])
        _require_in_library(user, book)
        page = data.validated_data["page"]
        count = book.pages.count()
        if page > count:
            raise ValidationError({"page": [f"Choose a page from 1 to {count}."]})
        try:
            with transaction.atomic():
                mark = Bookmark.objects.create(
                    user=user, book=book, page=page, note=data.validated_data.get("note", "")
                )
        except IntegrityError as error:
            raise ValidationError({"page": ["This page is already bookmarked."]}) from error
        return Response(BookmarkSerializer(mark).data, status=status.HTTP_201_CREATED)


class BookmarkDetailView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="bookmarks_update",
        request=BookmarkUpdateSerializer,
        responses={200: BookmarkSerializer, **ERRORS},
    )
    def patch(self, request: Request, bookmark_id: int) -> Response:
        # Scoped to the caller: someone else's id is simply "not found" (AC-039).
        mark = get_object_or_404(Bookmark, pk=bookmark_id, user=_reader(request))
        data = BookmarkUpdateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        mark.note = data.validated_data["note"]
        mark.save(update_fields=["note"])
        return Response(BookmarkSerializer(mark).data)

    @extend_schema(operation_id="bookmarks_delete", responses={204: None, **ERRORS})
    def delete(self, request: Request, bookmark_id: int) -> Response:
        get_object_or_404(Bookmark, pk=bookmark_id, user=_reader(request)).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RatingView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="books_rate",
        request=RatingInputSerializer,
        responses={200: RatingSummarySerializer, **ERRORS},
    )
    def put(self, request: Request, book_id: int) -> Response:
        """Give or change this Reader's rating (BR-10). One rating per Reader and book."""
        user = _reader(request)
        data = RatingInputSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        book = get_object_or_404(Book, pk=book_id)
        _require_in_library(user, book)
        Rating.objects.update_or_create(
            user=user, book=book, defaults={"value": data.validated_data["value"]}
        )
        totals = Rating.objects.filter(book=book).aggregate(avg=Avg("value"), n=Count("pk"))
        body = {
            "my_rating": data.validated_data["value"],
            "rating_avg": round(float(totals["avg"]), 1),
            "rating_count": totals["n"],
        }
        return Response(RatingSummarySerializer(body).data)


class PurchaseView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="books_purchase",
        request=None,
        responses={200: PurchaseSerializer, 201: PurchaseSerializer, **ERRORS},
    )
    def post(self, request: Request, book_id: int) -> Response:
        """A demo purchase: it records ownership at the current price. No payment is taken."""
        user = _reader(request)
        book = get_object_or_404(Book, pk=book_id)
        purchase, created = Purchase.objects.get_or_create(
            user=user, book=book, defaults={"price_paid": book.price}
        )
        LibraryEntry.objects.get_or_create(user=user, book=book)
        body = {"owned": True, "price_paid": purchase.price_paid}
        return Response(
            PurchaseSerializer(body).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )
