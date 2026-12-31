"""ASGI lifespan adapter."""
async def lifespan(app, receive, send) -> None:
    await app(scope={"type": "lifespan"}, receive=receive, send=send)
