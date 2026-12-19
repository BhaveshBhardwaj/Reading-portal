from django.urls import path

from engagement.views import BookmarkDetailView, BookmarkListView, PurchaseView, RatingView

urlpatterns = [
    path("bookmarks/", BookmarkListView.as_view(), name="bookmarks"),
    path("bookmarks/<int:bookmark_id>/", BookmarkDetailView.as_view(), name="bookmarks-detail"),
    path("books/<int:book_id>/purchase/", PurchaseView.as_view(), name="books-purchase"),
    path("books/<int:book_id>/rating/", RatingView.as_view(), name="books-rating"),
]
