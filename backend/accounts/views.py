import logging
from typing import Any

from django.contrib.auth import authenticate, login, logout
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.models import User
from accounts.serializers import (
    InvalidCredentials,
    LoginSerializer,
    SessionSerializer,
    SignupSerializer,
    UserSerializer,
)
from common.serializers import ErrorResponseSerializer

audit = logging.getLogger("portal.audit")

ERRORS = {
    400: ErrorResponseSerializer,
    403: ErrorResponseSerializer,
}


class CsrfView(APIView):
    """Sets the ``csrftoken`` cookie. The web app echoes it in ``X-CSRFToken`` on writes."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    @method_decorator(ensure_csrf_cookie)
    @extend_schema(operation_id="auth_csrf", auth=[], responses={204: None})
    def get(self, request: Request) -> Response:
        return Response(status=status.HTTP_204_NO_CONTENT)


@method_decorator(csrf_protect, name="dispatch")
class SignupView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "signup"

    @extend_schema(
        operation_id="auth_signup",
        auth=[],
        request=SignupSerializer,
        responses={201: UserSerializer, **ERRORS},
    )
    def post(self, request: Request) -> Response:
        serializer = SignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        audit.info("auth.signup", extra={"fields": {"user_id": user.pk}})
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = "login"

    @extend_schema(
        operation_id="auth_login",
        auth=[],
        request=LoginSerializer,
        responses={200: UserSerializer, **ERRORS},
    )
    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data: dict[str, Any] = serializer.validated_data
        user = authenticate(
            request._request,
            username=data["email"].strip().lower(),
            password=data["password"],
        )
        if not isinstance(user, User):
            audit.info("auth.login_failed")  # No email or password in the log.
            raise InvalidCredentials
        login(request._request, user)
        audit.info("auth.login_succeeded", extra={"fields": {"user_id": user.pk}})
        return Response(UserSerializer(user).data)


class LogoutView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        operation_id="auth_logout",
        request=None,
        responses={204: None, 403: ErrorResponseSerializer},
    )
    def post(self, request: Request) -> Response:
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = (IsAuthenticated,)

    @extend_schema(
        operation_id="auth_me",
        responses={200: UserSerializer, 401: ErrorResponseSerializer},
    )
    def get(self, request: Request) -> Response:
        user = request.user
        if not isinstance(user, User):
            raise NotAuthenticated
        return Response(UserSerializer(user).data)


class SessionView(APIView):
    """Who is signed in, if anyone. Always 200, so the page load logs no error when signed out."""

    permission_classes = (AllowAny,)

    @extend_schema(operation_id="auth_session", responses={200: SessionSerializer})
    def get(self, request: Request) -> Response:
        user = request.user
        body = {"user": UserSerializer(user).data if isinstance(user, User) else None}
        return Response(body)
