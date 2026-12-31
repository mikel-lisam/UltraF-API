"""Streaming response supporting sync and async iterables."""
from collections.abc import AsyncIterable, Iterable
from .response import Response

class StreamingResponse(Response):
    media_type = "application/octet-stream"

    def __init__(self, content: Iterable[bytes] | AsyncIterable[bytes], status_code: int = 200,
                 headers=None, media_type: str | None = None) -> None:
        self.body_iterator = content
        super().__init__(b"", status_code=status_code, headers=headers, media_type=media_type or self.media_type)
        self.headers.pop("content-length", None)

    async def __call__(self, scope, receive, send) -> None:
        await send({"type": "http.response.start", "status": self.status_code,
                    "headers": [(k.lower().encode(), v.encode()) for k, v in self.headers.items()]})
        if isinstance(self.body_iterator, AsyncIterable):
            async for chunk in self.body_iterator:
                await send({"type": "http.response.body", "body": chunk if isinstance(chunk, bytes) else str(chunk).encode()})
        else:
            for chunk in self.body_iterator:
                await send({"type": "http.response.body", "body": chunk if isinstance(chunk, bytes) else str(chunk).encode()})
        await send({"type": "http.response.body", "body": b"", "more_body": False})
