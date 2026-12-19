"""AC-006: no API route may fall back to a default permission by accident.

Every view must say what it allows (``AllowAny``, ``IsAuthenticated``, ``IsReader`` or
``IsAdminRole``). A new route that forgets fails this test, so access control cannot be skipped
by omission.
"""

from collections.abc import Iterator

from django.urls import URLPattern, URLResolver, get_resolver
from rest_framework.views import APIView


def _api_views(
    patterns: list[URLPattern | URLResolver], prefix: str = ""
) -> Iterator[tuple[str, type]]:
    for pattern in patterns:
        route = prefix + str(pattern.pattern)
        if isinstance(pattern, URLResolver):
            yield from _api_views(pattern.url_patterns, route)
        else:
            cls = getattr(pattern.callback, "cls", None)
            yield route, cls if cls is not None else pattern.callback  # type: ignore[misc]


def _declares_permissions(cls: type) -> bool:
    return any("permission_classes" in vars(base) for base in cls.__mro__ if base is not APIView)


def test_every_route_is_a_drf_view_that_declares_its_permissions() -> None:
    routes = list(_api_views(get_resolver().url_patterns))

    assert routes, "no routes found"
    undeclared = [
        route
        for route, cls in routes
        if not (isinstance(cls, type) and issubclass(cls, APIView) and _declares_permissions(cls))
    ]
    assert undeclared == []
