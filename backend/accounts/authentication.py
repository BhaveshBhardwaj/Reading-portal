from rest_framework.authentication import SessionAuthentication
from rest_framework.request import Request


class SessionAuthentication401(SessionAuthentication):
    """Session login that answers 401 (not 403) when no one is signed in (AC-006).

    DRF only uses 401 when the first authenticator advertises a challenge header. CSRF failures
    for signed-in users stay 403.
    """

    def authenticate_header(self, request: Request) -> str:
        return "Session"
