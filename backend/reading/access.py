from rest_framework.exceptions import APIException

from accounts.models import User
from catalog.models import Book
from engagement.models import Purchase


class PurchaseRequired(APIException):
    status_code = 402
    default_detail = "Buy this book to read it."
    default_code = "purchase_required"
    error_code = "purchase_required"


def can_read(user: User, book: Book) -> bool:
    """Free books are open to every Reader; paid books need a purchase."""
    return book.price == 0 or Purchase.objects.filter(user=user, book=book).exists()


def ensure_can_read(user: User, book: Book) -> None:
    if not can_read(user, book):
        raise PurchaseRequired
