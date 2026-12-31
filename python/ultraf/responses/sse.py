"""Server-sent events response."""
from .streaming import StreamingResponse


def _events(data, event=None, id=None):
    if event:
        yield f"event: {event}\n".encode()
    if id:
        yield f"id: {id}\n".encode()
    for line in str(data).splitlines() or [""]:
        yield f"data: {line}\n".encode()
    yield b"\n"

class SSEResponse(StreamingResponse):
    def __init__(self, content, status_code: int = 200, headers=None) -> None:
        if isinstance(content, (str, bytes, dict, list)):
            import json
            if isinstance(content, bytes):
                data = content.decode("utf-8")
            else:
                data = content if isinstance(content, str) else json.dumps(content)
            content = _events(data)
        super().__init__(content, status_code=status_code, headers=headers, media_type="text/event-stream")
        # ``Connection`` is a hop-by-hop header that HTTP/2 forbids; the
        # ``no-cache`` directive keeps proxies from buffering the stream.
        self.headers["cache-control"] = "no-cache"
