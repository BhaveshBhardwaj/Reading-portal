"""One error shape for the whole API: ``{"error": {"code", "message", "fields"}}``."""

import logging
from typing import Any

from django.db import DatabaseError, InterfaceError
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)

_MESSAGES = {
    status.HTTP_400_BAD_REQUEST: ("validation_error", "Check the highlighted fields."),
    status.HTTP_401_UNAUTHORIZED: ("not_authenticated", "Sign in to continue."),
    status.HTTP_403_FORBIDDEN: ("forbidden", "You do not have permission to do that."),
    status.HTTP_404_NOT_FOUND: ("not_found", "Not found."),
    status.HTTP_405_METHOD_NOT_ALLOWED: ("method_not_allowed", "That method is not allowed."),
    status.HTTP_429_TOO_MANY_REQUESTS: ("throttled", "Too many requests. Try again later."),
}


def error_body(
    code: str, message: str, fields: dict[str, list[str]] | None = None
) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "fields": fields or {}}}


def _flatten(detail: Any) -> dict[str, list[str]]:
    """Turn DRF validation detail into ``{field: [messages]}``."""
    if isinstance(detail, dict):
        return {str(key): _messages(value) for key, value in detail.items()}
    return {"non_field_errors": _messages(detail)}


def _messages(value: Any) -> list[str]:
    if isinstance(value, (list, tuple)):
        return [text for item in value for text in _messages(item)]
    if isinstance(value, dict):
        return [text for item in value.values() for text in _messages(item)]
    return [str(value)]


def api_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    if isinstance(exc, (DatabaseError, InterfaceError)):
        logger.error("api.database_unavailable", exc_info=exc)
        return Response(
            error_body("database_unavailable", "The database is unavailable. Try again shortly."),
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    response = drf_exception_handler(exc, context)
    if response is None:
        return None  # Unexpected error: Django logs it and returns the generic JSON 500.
    code, message = _MESSAGES.get(response.status_code, ("error", "The request failed."))
    fields: dict[str, list[str]] = {}
    if isinstance(exc, exceptions.ValidationError):
        fields = _flatten(exc.detail)
    custom_code = getattr(exc, "error_code", None)
    if isinstance(custom_code, str) and isinstance(exc, exceptions.APIException):
        code, message = custom_code, str(exc.detail)
    response.data = error_body(code, message, fields)
    return response
