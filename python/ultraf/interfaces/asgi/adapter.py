"""ASGI adapter for UltraF applications."""
from __future__ import annotations

from ultraf.responses import JSONResponse

from .request import request_from_scope


async def handle_http(app, scope: dict, receive, send) -> None:
    """Receive, validate, and dispatch one HTTP request through ``app.handle``."""
    maximum_body = int(
        app.config.get(
            "max_request_bytes", app.config.get("max_body_bytes", 10 * 1024 * 1024)
        )
    )
    body = b""
    while True:
        message = await receive()
        message_type = message.get("type")
        if message_type == "http.disconnect":
            return
        if message_type != "http.request":
            continue
        body += message.get("body", b"")
        if len(body) > maximum_body:
            response = JSONResponse({"detail": "Request body too large"}, status_code=413)
            await response(scope, receive, send)
            return
        if not message.get("more_body", False):
            break

    request = request_from_scope(scope, body)
    request.app = app
    response = await app.handle(request)
    await response(scope, receive, send)


class ASGIAdapter:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        scope_type = scope.get("type")
        if scope_type == "lifespan":
            # UltraF applications implement the ASGI lifespan protocol.  Keep
            # this delegation here for adapters used around other ASGI apps.
            await self.app(scope, receive, send)
            return
        if scope_type == "http":
            await handle_http(self.app, scope, receive, send)
            return
        if scope_type == "websocket" and hasattr(self.app, "websocket"):
            await self.app.websocket(scope, receive, send)
            return
        if scope_type == "websocket":
            await send({"type": "websocket.close", "code": 1000})
            return
        # Unknown protocol scopes are ignored as required by ASGI servers.

    def asgi(self):
        return self


__all__ = ["ASGIAdapter", "handle_http"]
