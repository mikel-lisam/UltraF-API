"""ASGI scope to request conversion."""
from ultraf.requests import Request

def request_from_scope(scope: dict, body: bytes = b"") -> Request:
    headers = {key.decode().lower(): value.decode() for key, value in scope.get("headers", [])}
    query = scope.get("query_string", b"").decode()
    path = scope.get("path", "/")
    return Request(scope["method"], path + (("?" + query) if query else ""), headers=headers, body=body)
