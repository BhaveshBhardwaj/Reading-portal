"""Shared fixtures (``client``, ``reader``, ``admin``) for every app's tests."""

from accounts.tests.conftest import admin, client, reader

__all__ = ["admin", "client", "reader"]
