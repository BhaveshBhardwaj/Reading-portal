"""Test-only URL set: the real API plus one endpoint per role guard."""

from django.urls import include, path
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole, IsReader


class AdminProbe(APIView):
    permission_classes = (IsAdminRole,)

    def get(self, request: Request) -> Response:
        return Response({"ok": True})


class ReaderProbe(APIView):
    permission_classes = (IsReader,)

    def get(self, request: Request) -> Response:
        return Response({"ok": True})


class AnyUserProbe(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request: Request) -> Response:
        return Response({"ok": True})


urlpatterns = [
    path("api/", include("accounts.urls")),
    path("probe/admin/", AdminProbe.as_view()),
    path("probe/reader/", ReaderProbe.as_view()),
    path("probe/any/", AnyUserProbe.as_view()),
]
