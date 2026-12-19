"""Serializers that only describe the shared error shape in the OpenAPI schema."""

from typing import Any

from rest_framework import serializers


class ErrorDetailSerializer(serializers.Serializer[dict[str, Any]]):
    code = serializers.CharField()
    message = serializers.CharField()
    # Named "fields" to match the JSON the API returns. This class only documents the shape in
    # the OpenAPI schema and is never instantiated, so shadowing Serializer.fields is harmless.
    fields = serializers.DictField(  # type: ignore[assignment]
        child=serializers.ListField(child=serializers.CharField())
    )


class ErrorResponseSerializer(serializers.Serializer[dict[str, Any]]):
    error = ErrorDetailSerializer()
