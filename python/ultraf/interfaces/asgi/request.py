"""ASGI scope to request conversion."""
from __future__ import annotations

from ultraf.requests import Request


def request_from_scope(scope: dict, body: bytes = b"") -> Request:
    # ASGI header names and values are byte strings encoded with latin-1.
    # Keep repeated fields as a list so Headers can retain every value.
    headers = [
        (key.decode("latin-1").lower(), value.decode("latin-1"))
        for key, value in scope.get("headers", [])
    ]
    query = scope.get("query_string", b"").decode("latin-1")
    path = scope.get("path", "/") or "/"
    request = Request(
        scope.get("method", "GET"),
        path + (("?" + query) if query else ""),
        headers=headers,
        body=body,
        client=scope.get("client"),
    )
    request.scope = scope
    return request


__all__ = ["request_from_scope"]
