from collections.abc import Callable

from django.http import HttpRequest, HttpResponse, JsonResponse

from common.exceptions import error_body

MAX_BODY_BYTES = 3_000_000  # a full 1,000,000-character book fits with room for JSON escaping
API_CSP = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"


class ApiSecurityHeadersMiddleware:
    """JSON responses never need to load anything, so the browser is told to load nothing."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        length = request.META.get("CONTENT_LENGTH") or "0"
        if length.isdecimal() and int(length) > MAX_BODY_BYTES:
            return JsonResponse(
                error_body("payload_too_large", "The request is too large."), status=413
            )
        response = self.get_response(request)
        response.headers.setdefault("Content-Security-Policy", API_CSP)
        response.headers.setdefault("Cache-Control", "no-store")
        return response
