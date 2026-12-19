from django.db.models import F, Q, QuerySet
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers, status
from rest_framework.generics import get_object_or_404
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.current import signed_in_user
from accounts.permissions import IsAdminRole, IsReader
from catalog.models import Book, Page
from catalog.queries import with_library_flag, with_stats
from catalog.serializers import (
    AdminBookDetailSerializer,
    AdminBookListSerializer,
    BookSummarySerializer,
    BookWriteSerializer,
    CatalogQuerySerializer,
    CategoryListSerializer,
    ChapterSerializer,
    ReaderPageSerializer,
)
from common.pagination import PortalPagination, paginated
from common.serializers import ErrorResponseSerializer
from engagement.models import Rating
from reading.access import ensure_can_read
from reading.models import LibraryEntry
from reading.progress import entry_percent

ERRORS = {
    400: ErrorResponseSerializer,
    401: ErrorResponseSerializer,
    403: ErrorResponseSerializer,
    404: ErrorResponseSerializer,
}

SEARCH_PARAMS = [
    OpenApiParameter("q", str, description="Title or author contains this text."),
    OpenApiParameter("category", str, description="Exact category."),
    OpenApiParameter("sort", str, enum=["title", "rating", "newest", "shortest", "longest"]),
    OpenApiParameter("page", int),
    OpenApiParameter("page_size", int, description="At most 50."),
]


SORTS = {
    "title": ("title", "id"),
    "rating": (F("rating_avg").desc(nulls_last=True), "-rating_count", "title"),
    "newest": ("-created_at", "-id"),
    "shortest": ("page_count", "title"),
    "longest": ("-page_count", "title"),
}


def _sorted(request: Request, queryset: QuerySet[Book]) -> QuerySet[Book]:
    key = request.query_params.get("sort", "title")
    return queryset.order_by(*SORTS.get(key, SORTS["title"]))


def _filtered(request: Request, queryset: QuerySet[Book]) -> QuerySet[Book]:
    """Applies ``q`` and ``category``. Text is matched literally (no wildcards, no SQL)."""
    query = CatalogQuerySerializer(data=request.query_params)
    query.is_valid(raise_exception=True)
    text = query.validated_data.get("q", "").strip()
    category = query.validated_data.get("category", "").strip()
    if text:
        queryset = queryset.filter(Q(title__icontains=text) | Q(author__icontains=text))
    if category:
        queryset = queryset.filter(category=category)
    return queryset


class BookListView(APIView):
    """The catalog a Reader browses and searches (FR-024, FR-025)."""

    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="books_list",
        parameters=SEARCH_PARAMS,
        responses={200: paginated(BookSummarySerializer), **ERRORS},
    )
    def get(self, request: Request) -> Response:
        user = signed_in_user(request)
        books = _sorted(
            request, with_library_flag(with_stats(_filtered(request, Book.objects.all())), user)
        )
        paginator = PortalPagination()
        page = paginator.paginate_queryset(books, request, view=self)
        return paginator.get_paginated_response(BookSummarySerializer(page, many=True).data)


class CategoryListView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="books_categories",
        responses={200: CategoryListSerializer, **ERRORS},
    )
    def get(self, request: Request) -> Response:
        names = Book.objects.order_by("category").values_list("category", flat=True).distinct()
        return Response({"categories": list(names)})


class MyLibraryStateSerializer(serializers.Serializer[object]):
    status = serializers.ChoiceField(choices=LibraryEntry.Status.choices)
    last_page = serializers.IntegerField()
    percent = serializers.IntegerField()


class BookDetailSerializer(BookSummarySerializer):
    chapters = ChapterSerializer(many=True)
    my_library = MyLibraryStateSerializer(allow_null=True)
    my_rating = serializers.IntegerField(allow_null=True)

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
            "description",
            "chapters",
            "my_library",
            "my_rating",
        )
        read_only_fields = fields


class BookDetailView(APIView):
    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="books_detail",
        responses={200: BookDetailSerializer, **ERRORS},
    )
    def get(self, request: Request, book_id: int) -> Response:
        user = signed_in_user(request)
        books = with_library_flag(with_stats(Book.objects.all()), user)
        book = get_object_or_404(books, pk=book_id)
        page_count = int(getattr(book, "page_count", 0))
        entry = LibraryEntry.objects.filter(user=user, book=book).first()
        rating = Rating.objects.filter(user=user, book=book).first()
        data = BookSummarySerializer(book).data
        data["description"] = book.description
        data["chapters"] = [
            {"title": p.chapter_title, "page": p.number}
            for p in Page.objects.filter(book=book).exclude(chapter_title="")
        ]
        data["my_library"] = (
            None
            if entry is None
            else {
                "status": entry.status,
                "last_page": min(entry.last_page, page_count) or 1,
                "percent": entry_percent(entry, page_count),
            }
        )
        data["my_rating"] = None if rating is None else rating.value
        return Response(data)


class ReaderPageView(APIView):
    """One page of text. An out-of-range number is a 404 (AC-027)."""

    permission_classes = (IsReader,)

    @extend_schema(
        operation_id="books_page",
        responses={200: ReaderPageSerializer, **ERRORS},
    )
    def get(self, request: Request, book_id: int, number: int) -> Response:
        book = get_object_or_404(Book, pk=book_id)
        ensure_can_read(signed_in_user(request), book)
        page = get_object_or_404(Page, book=book, number=number)
        body = {
            "number": page.number,
            "page_count": book.pages.count(),
            "chapter_title": page.chapter_title,
            "text": page.text,
        }
        return Response(ReaderPageSerializer(body).data)


class AdminBookListView(APIView):
    """Admin: list and create books (FR-006, FR-007, FR-040)."""

    permission_classes = (IsAdminRole,)

    @extend_schema(
        operation_id="admin_books_list",
        parameters=SEARCH_PARAMS,
        responses={200: paginated(AdminBookListSerializer), **ERRORS},
    )
    def get(self, request: Request) -> Response:
        books = with_stats(_filtered(request, Book.objects.all()))
        paginator = PortalPagination()
        page = paginator.paginate_queryset(books, request, view=self)
        return paginator.get_paginated_response(AdminBookListSerializer(page, many=True).data)

    @extend_schema(
        operation_id="admin_books_create",
        request=BookWriteSerializer,
        responses={201: AdminBookDetailSerializer, **ERRORS},
    )
    def post(self, request: Request) -> Response:
        serializer = BookWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        book = serializer.save()
        return Response(AdminBookDetailSerializer(book).data, status=status.HTTP_201_CREATED)


class AdminBookDetailView(APIView):
    permission_classes = (IsAdminRole,)

    @extend_schema(
        operation_id="admin_books_detail",
        responses={200: AdminBookDetailSerializer, **ERRORS},
    )
    def get(self, request: Request, book_id: int) -> Response:
        book = get_object_or_404(Book.objects.prefetch_related("pages"), pk=book_id)
        return Response(AdminBookDetailSerializer(book).data)

    @extend_schema(
        operation_id="admin_books_replace",
        request=BookWriteSerializer,
        responses={200: AdminBookDetailSerializer, **ERRORS},
    )
    def put(self, request: Request, book_id: int) -> Response:
        book = get_object_or_404(Book, pk=book_id)
        serializer = BookWriteSerializer(book, data=request.data)
        serializer.is_valid(raise_exception=True)
        book = serializer.save()
        book.refresh_from_db()
        return Response(AdminBookDetailSerializer(book).data)

    @extend_schema(operation_id="admin_books_delete", responses={204: None, **ERRORS})
    def delete(self, request: Request, book_id: int) -> Response:
        # Pages, library entries, bookmarks, ratings and activity go with it (BR-12).
        get_object_or_404(Book, pk=book_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
