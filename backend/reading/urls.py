from django.urls import path

from reading.views import LibraryEntryView, LibraryView, OpenBookView, ProgressView

urlpatterns = [
    path("library/", LibraryView.as_view(), name="library"),
    path("library/<int:book_id>/", LibraryEntryView.as_view(), name="library-entry"),
    path("library/<int:book_id>/progress/", ProgressView.as_view(), name="library-progress"),
    path("books/<int:book_id>/open/", OpenBookView.as_view(), name="books-open"),
]
