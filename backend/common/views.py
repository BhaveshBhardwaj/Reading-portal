import logging

from django.db import DatabaseError, InterfaceError, connection
from django.http import HttpRequest, JsonResponse
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from common.exceptions import error_body

logger = logging.getLogger(__name__)


def csrf_failure(request: HttpRequest, reason: str = "") -> JsonResponse:
    """JSON 403 for a missing or wrong CSRF token. The reason is not exposed to the client."""
    return JsonResponse(
        error_body("csrf_failed", "Your session could not be verified. Reload and try again."),
        status=403,
    )


def server_error(request: HttpRequest) -> JsonResponse:
    """Generic JSON 500. Details are logged by Django, never sent to the client."""
    return JsonResponse(error_body("server_error", "Something went wrong on our side."), status=500)


class HealthSerializer(serializers.Serializer[dict[str, str]]):
    status = serializers.ChoiceField(choices=["ok", "unavailable"])


class HealthView(APIView):
    """Reports whether the API can reach the database. Public, and reveals nothing else."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    @extend_schema(
        operation_id="health_check",
        auth=[],
        responses={200: HealthSerializer, 503: HealthSerializer},
    )
    def get(self, request: Request) -> Response:
        headers = {"Cache-Control": "no-store"}
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except (DatabaseError, InterfaceError):
            logger.warning("health.database_unavailable")
            return Response({"status": "unavailable"}, status=503, headers=headers)
        return Response({"status": "ok"}, headers=headers)
