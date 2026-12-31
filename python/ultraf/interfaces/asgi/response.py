"""ASGI response sending helpers."""
async def send_response(response, send) -> None:
    await response({"type": "http"}, None, send)
