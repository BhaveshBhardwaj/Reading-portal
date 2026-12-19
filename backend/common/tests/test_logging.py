import json
import logging
import sys

from common.logging import JsonFormatter


def _record(message: str, **extra: object) -> logging.LogRecord:
    record = logging.LogRecord("portal.test", logging.WARNING, __file__, 1, message, None, None)
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_formats_one_json_object_with_the_standard_keys() -> None:
    line = JsonFormatter().format(_record("health.database_unavailable"))

    payload = json.loads(line)
    assert "\n" not in line
    assert payload["event"] == "health.database_unavailable"
    assert payload["level"] == "WARNING"
    assert payload["logger"] == "portal.test"
    assert payload["timestamp"].endswith("+00:00")
    assert "fields" not in payload


def test_includes_structured_fields_when_given() -> None:
    line = JsonFormatter().format(_record("book.deleted", fields={"actor_id": 1, "book_id": 7}))

    assert json.loads(line)["fields"] == {"actor_id": 1, "book_id": 7}


def test_includes_the_exception_text() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        record = _record("request.failed")
        record.exc_info = sys.exc_info()

    payload = json.loads(JsonFormatter().format(record))

    assert "ValueError: boom" in payload["exception"]
