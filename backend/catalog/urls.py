from django.urls import path

from catalog.views import (
    AdminBookDetailView,
    AdminBookListView,
    BookDetailView,
    BookListView,
    CategoryListView,
    ReaderPageView,
)

urlpatterns = [
    path("books/", BookListView.as_view(), name="books"),
    path("books/categories/", CategoryListView.as_view(), name="books-categories"),
    path("books/<int:book_id>/", BookDetailView.as_view(), name="books-detail"),
    path("books/<int:book_id>/pages/<int:number>/", ReaderPageView.as_view(), name="books-page"),
    path("admin/books/", AdminBookListView.as_view(), name="admin-books"),
    path("admin/books/<int:book_id>/", AdminBookDetailView.as_view(), name="admin-books-detail"),
]
