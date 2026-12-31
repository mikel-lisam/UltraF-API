"""Framework response primitives and ASGI response delivery."""
from __future__ import annotations

import inspect
from typing import Any, Mapping

from ultraf.requests.headers import Headers
from ultraf.serialization import json_dumps

_UNSET = object()


class Response:
    media_type = "text/plain"

    def __init__(
        self,
        content: Any = "",
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
        media_type: str | None = None,
        background: Any = None,
        data: Any = _UNSET,
    ) -> None:
        is_data = data is not _UNSET
        if is_data:
            if content not in ("", None):
                raise TypeError("Specify either content or data, not both")
            content = data
        if content is None and not is_data:
            content = b""
        if is_data and not isinstance(content, (bytes, str)):
            content = json_dumps(content, ensure_ascii=False).encode("utf-8")
            media_type = media_type or "application/json"
        if isinstance(content, bytes):
            body = content
        else:
            body = str(content).encode("utf-8")
        self.status_code = int(status_code)
        self.headers = Headers(headers)
        if media_type is not None:
            self.media_type = media_type
        self.background = background
        self._original_body_length = len(body)
        if self.status_code in {204, 304}:
            body = b""
            self._original_body_length = 0
        self.body = body
        self.headers["content-length"] = str(len(body))
        if self.media_type and self.status_code not in {204, 304}:
            self.headers.setdefault(
                "content-type",
                self.media_type + ("; charset=utf-8" if self.media_type.startswith("text/") else ""),
            )
        else:
            self.headers.pop("content-type", None)

    @property
    def text(self) -> str:
        return self.body.decode("utf-8", errors="replace")

    def json(self) -> Any:
        import json

        return json.loads(self.body) if self.body else None

    async def __call__(self, scope, receive, send) -> None:
        response_headers = {
            key.lower(): value for key, value in self.headers.items()
        }
        is_head = scope.get("method", "").upper() == "HEAD"
        if is_head and self.status_code not in {204, 304}:
            response_headers["content-length"] = str(self._original_body_length)
            body = b""
        elif self.status_code in {204, 304}:
            response_headers["content-length"] = "0"
            body = b""
        else:
            body = self.body
        await send({
            "type": "http.response.start",
            "status": self.status_code,
            "headers": [
                (key.encode("latin-1"), value.encode("latin-1"))
                for key, value in response_headers.items()
            ],
        })
        await send({"type": "http.response.body", "body": body, "more_body": False})
        if self.background is not None:
            result = self.background() if callable(self.background) else self.background
            if inspect.isawaitable(result):
                await result


__all__ = ["Response"]
