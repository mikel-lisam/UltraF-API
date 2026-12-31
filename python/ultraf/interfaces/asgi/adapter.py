"""ASGI adapter for UltraF applications."""
from .request import request_from_scope

class ASGIAdapter:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "lifespan":
            await self.app(scope, receive, send)
            return
        body = b""
        while True:
            message = await receive()
            body += message.get("body", b"")
            if not message.get("more_body", False):
                break
        request = request_from_scope(scope, body)
        response = await self.app.handle(request)
        await response(scope, receive, send)

    def asgi(self):
        return self
