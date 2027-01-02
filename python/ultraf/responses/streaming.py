"""Streaming response supporting sync and async iterables."""
import inspect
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
        self.body_iterator: Iterable[bytes | str] | AsyncIterable[bytes | str] = content
        super().__init__(b"", status_code=status_code, headers=headers, media_type=media_type or self.media_type)
        self.headers.pop("content-length", None)

    @staticmethod
    def _chunk_bytes(chunk: bytes | str) -> bytes:
        return chunk if isinstance(chunk, bytes) else str(chunk).encode()

    async def collect_body(self, limit: int | None = None) -> bytes:
        """Consume the iterator and return the full body as bytes.

        Non-ASGI consumers (the test client, the WSGI adapter, Studio
        execution) use this to materialize a streaming response instead of
        observing the empty ``body`` placeholder.  The iterator is consumed
        exactly once.
        """
        chunks: list[bytes] = []
        total = 0
        if isinstance(self.body_iterator, AsyncIterable):
            async for chunk in self.body_iterator:
                data = self._chunk_bytes(chunk)
                total += len(data)
                if limit is not None and total > limit:
                    raise ValueError("Streaming body exceeds limit")
                chunks.append(data)
        else:
            for chunk in self.body_iterator:
                data = self._chunk_bytes(chunk)
                total += len(data)
                if limit is not None and total > limit:
                    raise ValueError("Streaming body exceeds limit")
                chunks.append(data)
        return b"".join(chunks)

    async def _run_background(self) -> None:
        if self.background is not None:
            result = self.background() if callable(self.background) else self.background
            if inspect.isawaitable(result):
                await result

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
            await self._run_background()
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
        await self._run_background()


__all__ = ["StreamingResponse"]
