# Streaming

Return `StreamingResponse` with a synchronous or asynchronous iterable of byte chunks.

```python
async def chunks():
    yield b"first"
    yield b"second"

return StreamingResponse(chunks(), media_type="text/plain")
```

For browser-friendly event streams, use `SSEResponse`.
