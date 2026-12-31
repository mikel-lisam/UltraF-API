# Server-sent events

`SSEResponse` sets `text/event-stream`, disables caching, and accepts an async iterable of encoded events.

```python
async def events():
    yield b"event: update\ndata: {\"value\": 1}\n\n"
```

The Studio event-stream service can parse and consume these events.
