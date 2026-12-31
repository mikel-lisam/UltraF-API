"""Streaming response supporting sync and async iterables."""
from collections.abc import AsyncIterable, Iterable

from .response import Response


class StreamingResponse(Response):
    media_type = "application/octet-stream"

    def __init__(
        self,
        content: Iterable[bytes | str] | AsyncIterable[bytes | str] | bytes | str,
        status_code: int = 200,
        headers=None,
        media_type: str | None = None,
    ) -> None:
        if isinstance(content, (bytes, str)):
            content = [content]
        self.body_iterator = content
        super().__init__(b"", status_code=status_code, headers=headers, media_type=media_type or self.media_type)
        self.headers.pop("content-length", None)

    @staticmethod
    def _chunk_bytes(chunk: bytes | str) -> bytes:
        return chunk if isinstance(chunk, bytes) else str(chunk).encode()

    async def __call__(self, scope, receive, send) -> None:
        await send({
            "type": "http.response.start",
            "status": self.status_code,
            "headers": [
                (key.lower().encode("latin-1"), value.encode("latin-1"))
                for key, value in self.headers.items()
            ],
        })
        if scope.get("method", "").upper() == "HEAD":
            await send({"type": "http.response.body", "body": b"", "more_body": False})
            return
        if isinstance(self.body_iterator, AsyncIterable):
            async for chunk in self.body_iterator:
                await send({
                    "type": "http.response.body",
                    "body": self._chunk_bytes(chunk),
                    "more_body": True,
                })
        else:
            for chunk in self.body_iterator:
                await send({
                    "type": "http.response.body",
                    "body": self._chunk_bytes(chunk),
                    "more_body": True,
                })
        await send({"type": "http.response.body", "body": b"", "more_body": False})


__all__ = ["StreamingResponse"]
