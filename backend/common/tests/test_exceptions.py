import json
from typing import Any

import pytest
from django.db import OperationalError
from django.test import RequestFactory
from rest_framework import exceptions

from common.exceptions import api_exception_handler, error_body
from common.views import csrf_failure, server_error


def handle(exc: Exception) -> Any:
    return api_exception_handler(exc, {})


def test_validation_errors_list_each_field() -> None:
    response = handle(exceptions.ValidationError({"email": ["Bad."], "name": ["Required."]}))

    assert response.status_code == 400
    assert response.data == error_body(
        "validation_error",
        "Check the highlighted fields.",
        {"email": ["Bad."], "name": ["Required."]},
    )


def test_a_plain_list_of_errors_becomes_non_field_errors() -> None:
    response = handle(exceptions.ValidationError(["Nope."]))

    assert response.data["error"]["fields"] == {"non_field_errors": ["Nope."]}


@pytest.mark.parametrize(
    ("exc", "status", "code"),
    [
        (exceptions.NotAuthenticated(), 401, "not_authenticated"),
        (exceptions.PermissionDenied(), 403, "forbidden"),
        (exceptions.NotFound(), 404, "not_found"),
        (exceptions.MethodNotAllowed("PUT"), 405, "method_not_allowed"),
        (exceptions.Throttled(), 429, "throttled"),
    ],
)
def test_standard_errors_use_one_shape(exc: Exception, status: int, code: str) -> None:
    response = handle(exc)

    assert response.status_code == status
    assert set(response.data) == {"error"}
    assert response.data["error"]["code"] == code


def test_a_database_error_is_a_503_that_hides_the_cause() -> None:
    response = handle(OperationalError("connection to server at 10.0.0.5 refused"))

    assert response.status_code == 503
    assert response.data["error"]["code"] == "database_unavailable"
    assert "10.0.0.5" not in json.dumps(response.data)


def test_an_unexpected_error_is_left_for_django_to_log() -> None:
    assert handle(RuntimeError("boom")) is None


def test_json_500_and_csrf_failure_pages_do_not_leak_details() -> None:
    request = RequestFactory().get("/")

    server = server_error(request)
    csrf = csrf_failure(request, reason="Origin checking failed - http://evil.test")

    assert server.status_code == 500
    assert json.loads(server.content)["error"]["code"] == "server_error"
    assert csrf.status_code == 403
    assert "evil.test" not in csrf.content.decode()
