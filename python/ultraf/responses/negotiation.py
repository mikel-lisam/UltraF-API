"""Content negotiation helpers."""
from .response import Response
from .json import JSONResponse
from .html import HTMLResponse
from .text import TextResponse

def negotiate(accept: str | None, content: dict) -> Response:
    accept = accept or "application/json"
    if "text/html" in accept:
        return HTMLResponse(f"<pre>{content}</pre>")
    if "text/plain" in accept:
        return TextResponse(str(content))
    return JSONResponse(content)
