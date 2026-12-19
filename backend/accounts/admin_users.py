"""Admin: manage user accounts (FR-010 to FR-013, BR-13)."""

from typing import Any

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers, status
from rest_framework.exceptions import APIException
from rest_framework.generics import get_object_or_404
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User, normalize_email
from accounts.permissions import IsAdminRole
from accounts.serializers import PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH
from common.pagination import PortalPagination, paginated
from common.serializers import ErrorResponseSerializer

ERRORS = {
    400: ErrorResponseSerializer,
    401: ErrorResponseSerializer,
    403: ErrorResponseSerializer,
    404: ErrorResponseSerializer,
    409: ErrorResponseSerializer,
}


class CannotRemoveSelf(APIException):
    status_code = 409
    default_detail = "You cannot delete your own account."
    default_code = "cannot_delete_self"
    error_code = "cannot_delete_self"


class LastAdmin(APIException):
    status_code = 409
    default_detail = "At least one Admin must remain."
    default_code = "last_admin"
    error_code = "last_admin"


class AdminUserSerializer(serializers.ModelSerializer[User]):
    """What an Admin sees of an account. There is no password or hash field at all (AC-015)."""

    class Meta:
        model = User
        fields = ("id", "email", "name", "role", "date_joined")
        read_only_fields = fields


def _check_password(value: str) -> str:
    try:
        password_validation.validate_password(value)
    except DjangoValidationError as error:
        raise serializers.ValidationError(list(error.messages)) from error
    return value


class AdminUserWriteSerializer(serializers.Serializer[User]):
    """Create (all fields required) or update (any subset) an account."""

    name = serializers.CharField(max_length=100)
    email = serializers.EmailField(max_length=254)
    role = serializers.ChoiceField(choices=User.Role.choices)
    password = serializers.CharField(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH,
        write_only=True,
        trim_whitespace=False,
    )

    def validate_email(self, value: str) -> str:
        email = normalize_email(value)
        taken = User.objects.filter(email=email)
        if self.instance is not None:
            taken = taken.exclude(pk=self.instance.pk)
        if taken.exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def validate_password(self, value: str) -> str:
        return _check_password(value)

    def create(self, validated_data: dict[str, Any]) -> User:
        try:
            return User.objects.create_user(**validated_data)
        except (IntegrityError, DjangoValidationError) as error:
            raise serializers.ValidationError(
                {"email": ["An account with this email already exists."]}
            ) from error

    def update(self, instance: User, validated_data: dict[str, Any]) -> User:
        password = validated_data.pop("password", None)
        new_role = validated_data.get("role")
        with transaction.atomic():
            if new_role == User.Role.READER and instance.role == User.Role.ADMIN:
                _ensure_another_admin(instance)
            for field, value in validated_data.items():
                setattr(instance, field, value)
            if password is not None:
                # A new password also signs out every session that used the old one.
                instance.set_password(password)
            try:
                instance.save()
            except IntegrityError as error:
                raise serializers.ValidationError(
                    {"email": ["An account with this email already exists."]}
                ) from error
        return instance


def _ensure_another_admin(user: User) -> None:
    """Refuse to remove the last Admin, locking others to avoid two concurrent removals."""
    admins = list(User.objects.select_for_update().filter(role=User.Role.ADMIN, is_active=True))
    if not any(admin.pk != user.pk for admin in admins):
        raise LastAdmin


class AdminUserListView(APIView):
    permission_classes = (IsAdminRole,)

    @extend_schema(
        operation_id="admin_users_list",
        parameters=[
            OpenApiParameter("q", str, description="Name or email contains this text."),
            OpenApiParameter("role", str, enum=["ADMIN", "READER"]),
            OpenApiParameter("page", int),
            OpenApiParameter("page_size", int),
        ],
        responses={200: paginated(AdminUserSerializer), **ERRORS},
    )
    def get(self, request: Request) -> Response:
        users = User.objects.order_by("name", "id")
        text = request.query_params.get("q", "").strip()[:100]
        role = request.query_params.get("role", "")
        if text:
            users = users.filter(Q(name__icontains=text) | Q(email__icontains=text))
        if role in User.Role.values:
            users = users.filter(role=role)
        paginator = PortalPagination()
        page = paginator.paginate_queryset(users, request, view=self)
        return paginator.get_paginated_response(AdminUserSerializer(page, many=True).data)

    @extend_schema(
        operation_id="admin_users_create",
        request=AdminUserWriteSerializer,
        responses={201: AdminUserSerializer, **ERRORS},
    )
    def post(self, request: Request) -> Response:
        serializer = AdminUserWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(AdminUserSerializer(user).data, status=status.HTTP_201_CREATED)


class AdminUserDetailView(APIView):
    permission_classes = (IsAdminRole,)

    @extend_schema(
        operation_id="admin_users_detail",
        responses={200: AdminUserSerializer, **ERRORS},
    )
    def get(self, request: Request, user_id: int) -> Response:
        return Response(AdminUserSerializer(get_object_or_404(User, pk=user_id)).data)

    @extend_schema(
        operation_id="admin_users_update",
        request=AdminUserWriteSerializer(partial=True),
        responses={200: AdminUserSerializer, **ERRORS},
    )
    def patch(self, request: Request, user_id: int) -> Response:
        user = get_object_or_404(User, pk=user_id)
        serializer = AdminUserWriteSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(AdminUserSerializer(user).data)

    @extend_schema(operation_id="admin_users_delete", responses={204: None, **ERRORS})
    def delete(self, request: Request, user_id: int) -> Response:
        user = get_object_or_404(User, pk=user_id)
        if user.pk == request.user.pk:
            raise CannotRemoveSelf
        with transaction.atomic():
            if user.role == User.Role.ADMIN:
                _ensure_another_admin(user)
            # Their library, progress, bookmarks, ratings and activity go with them (BR-12).
            user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
