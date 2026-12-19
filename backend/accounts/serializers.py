from typing import Any

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from rest_framework import serializers
from rest_framework.exceptions import APIException

from accounts.models import User, normalize_email

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128


class InvalidCredentials(APIException):
    """Wrong email or password. One message for both, so it never reveals which exists."""

    status_code = 400
    default_detail = "Email or password is incorrect."
    default_code = "invalid_credentials"
    error_code = "invalid_credentials"


class UserSerializer(serializers.ModelSerializer[User]):
    class Meta:
        model = User
        fields = ("id", "email", "name", "role")
        read_only_fields = fields


class SessionSerializer(serializers.Serializer[object]):
    user = UserSerializer(allow_null=True)


class SignupSerializer(serializers.Serializer[User]):
    """Public sign-up. It can only create Readers; any ``role`` in the request is ignored."""

    name = serializers.CharField(max_length=100)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH,
        write_only=True,
        trim_whitespace=False,
    )

    def validate_email(self, value: str) -> str:
        email = normalize_email(value)
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def validate_password(self, value: str) -> str:
        try:
            password_validation.validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages)) from exc
        return value

    def create(self, validated_data: dict[str, Any]) -> User:
        try:
            return User.objects.create_user(
                email=validated_data["email"],
                name=validated_data["name"],
                password=validated_data["password"],
                role=User.Role.READER,
            )
        except (IntegrityError, DjangoValidationError) as exc:
            # Two sign-ups racing for one email: the database constraint decides.
            raise serializers.ValidationError(
                {"email": ["An account with this email already exists."]}
            ) from exc


class LoginSerializer(serializers.Serializer[dict[str, str]]):
    email = serializers.CharField(max_length=254)
    password = serializers.CharField(
        max_length=PASSWORD_MAX_LENGTH, write_only=True, trim_whitespace=False
    )
