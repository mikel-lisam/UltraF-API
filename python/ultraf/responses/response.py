"""Framework response primitives."""
from typing import Any, Mapping
from . import status

class Response:
    media_type = "text/plain"

    def __init__(self, content: Any = "", status_code: int = status.HTTP_200_OK,
                 headers: Mapping[str, str] | None = None, media_type: str | None = None,
                 background=None) -> None:
        self.status_code = status_code
        self.headers = dict(headers or {})
        if media_type is not None:
            self.media_type = media_type
        self.background = background
        if content is None:
            content = b""
        if isinstance(content, bytes):
            self.body = content
        else:
            self.body = str(content).encode("utf-8")
        self.headers.setdefault("content-length", str(len(self.body)))
        if self.media_type:
            self.headers.setdefault("content-type", self.media_type + ("; charset=utf-8" if self.media_type.startswith("text/") else ""))

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", errors="replace")

    def json(self) -> Any:
        import json
        return json.loads(self.body)

    async def __call__(self, scope, receive, send) -> None:
        # A small ASGI-compatible response interface.
        await send({"type": "http.response.start", "status": self.status_code,
                    "headers": [(k.lower().encode(), v.encode()) for k, v in self.headers.items()]})
        await send({"type": "http.response.body", "body": self.body})
