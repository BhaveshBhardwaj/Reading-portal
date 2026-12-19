from rest_framework.exceptions import NotAuthenticated
from rest_framework.request import Request

from accounts.models import User


def signed_in_user(request: Request) -> User:
    """The account making the request. Permission classes have already let it through."""
    user = request.user
    if not isinstance(user, User):
        raise NotAuthenticated
    return user
