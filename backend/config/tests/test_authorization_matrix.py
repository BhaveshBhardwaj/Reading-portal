"""AC-006 / AC-007: every guarded route, method by method.

For each route that requires a role this calls every method it supports as a visitor (must be
401), and as the wrong role (must be 403). The routes come from the URL configuration, so a new
endpoint is covered the moment it is added.
"""

import re
from collections.abc import Iterator

import pytest
from django.urls import URLPattern, URLResolver, get_resolver
from rest_framework.test import APIClient
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdminRole, IsReader
from accounts.tests.conftest import csrf_headers, sign_in

METHODS = ("get", "post", "put", "patch", "delete")


def _routes(
    patterns: list[URLPattern | URLResolver], prefix: str = ""
) -> Iterator[tuple[str, type[APIView]]]:
    for pattern in patterns:
        route = prefix + str(pattern.pattern)
        if isinstance(pattern, URLResolver):
            yield from _routes(pattern.url_patterns, route)
        else:
            cls = getattr(pattern.callback, "cls", None)
            if isinstance(cls, type) and issubclass(cls, APIView):
                yield "/" + re.sub(r"<[^>]+>", "1", route), cls


def _guarded(guard: type) -> list[tuple[str, str]]:
    cases: list[tuple[str, str]] = []
    for path, cls in _routes(get_resolver().url_patterns):
        if guard in cls.permission_classes:
            cases.extend((path, m) for m in METHODS if hasattr(cls, m))
    return cases


READER_ROUTES = _guarded(IsReader)
ADMIN_ROUTES = _guarded(IsAdminRole)


def test_the_matrix_actually_found_the_routes() -> None:
    assert len(READER_ROUTES) >= 15
    assert len(ADMIN_ROUTES) >= 10


def _call(client: APIClient, path: str, method: str) -> int:
    headers = csrf_headers(client)
    return getattr(client, method)(path, {}, format="json", **headers).status_code  # type: ignore[no-any-return]


@pytest.mark.django_db
@pytest.mark.parametrize(("path", "method"), READER_ROUTES + ADMIN_ROUTES)
def test_visitors_get_401_on_every_guarded_route(path: str, method: str) -> None:
    assert _call(APIClient(enforce_csrf_checks=True), path, method) == 401


@pytest.mark.django_db
@pytest.mark.parametrize(("path", "method"), READER_ROUTES)
def test_admins_get_403_on_every_reader_route(admin: User, path: str, method: str) -> None:
    client = APIClient(enforce_csrf_checks=True)
    sign_in(client, admin.email)

    assert _call(client, path, method) == 403


@pytest.mark.django_db
@pytest.mark.parametrize(("path", "method"), ADMIN_ROUTES)
def test_readers_get_403_on_every_admin_route(reader: User, path: str, method: str) -> None:
    client = APIClient(enforce_csrf_checks=True)
    sign_in(client, reader.email)

    assert _call(client, path, method) == 403
