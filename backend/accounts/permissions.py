from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from accounts.models import User


def _signed_in_role(request: Request) -> str | None:
    user = request.user
    if not getattr(user, "is_authenticated", False) or not getattr(user, "is_active", False):
        return None
    role = getattr(user, "role", None)
    return role if isinstance(role, str) else None


class IsReader(BasePermission):
    """Reader features. Admins are refused: they manage the portal, they do not read (A-04)."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return _signed_in_role(request) == User.Role.READER


class IsAdminRole(BasePermission):
    """Admin features. Readers are refused."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return _signed_in_role(request) == User.Role.ADMIN
