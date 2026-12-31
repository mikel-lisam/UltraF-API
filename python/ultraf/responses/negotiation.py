"""Content negotiation helpers."""
from html import escape

from .html import HTMLResponse
from .json import JSONResponse
from .response import Response
from .text import TextResponse

_OFFERINGS = {"text/html": HTMLResponse, "text/plain": TextResponse, "application/json": JSONResponse}


def _parse_accept(accept: str) -> list[tuple[str, float]]:
    """Parse an Accept header into ordered ``(media_type, quality)`` pairs.

    Missing or malformed entries are skipped rather than aborting negotiation.
    """
    offerings: list[tuple[str, float]] = []
    for part in accept.split(","):
        piece = part.strip()
        if not piece:
            continue
        segments = piece.split(";")
        media_type = segments[0].strip().lower()
        if not media_type:
            continue
        quality = 1.0
        for parameter in segments[1:]:
            name, _, value = parameter.strip().partition("=")
            if name.lower() == "q":
                try:
                    quality = float(value)
                except ValueError:
                    quality = 0.0
        if quality <= 0:
            continue
        offerings.append((media_type, quality))
    offerings.sort(key=lambda item: item[1], reverse=True)
    return offerings


def negotiate(accept: str | None, content: dict) -> Response:
    """Return the best response for ``accept`` from the supported types.

    ``text/html`` output is HTML-escaped so nested content cannot inject
    markup, and preference order follows the client's quality values.
    """
    for media_type, _quality in _parse_accept(accept or "application/json"):
        if media_type == "text/html":
            return HTMLResponse(f"<pre>{escape(str(content))}</pre>")
        if media_type == "text/plain":
            return TextResponse(str(content))
        if media_type in ("application/json", "*/*"):
            return JSONResponse(content)
    return JSONResponse(content)


__all__ = ["negotiate"]
