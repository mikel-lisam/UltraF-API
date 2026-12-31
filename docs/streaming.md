# Streaming

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Streaming lets you send data to clients progressively instead of waiting for the complete response.
This is essential for large datasets, real-time data feeds, file downloads, and long-running
computations. UltraF provides `StreamingResponse` for chunked data transfer.

## Table of Contents

- [Streaming Overview](#streaming-overview)
- [Streaming Responses](#streaming-responses)
- [Async vs Sync Generators](#async-vs-sync-generators)
- [Streaming Large Files](#streaming-large-files)
- [Streaming Progress Updates](#streaming-progress-updates)
- [Streaming Best Practices](#streaming-best-practices)

## Streaming Overview

A regular response sends all data at once:

```
Client ──[full response]── Server
```

A streaming response sends data in chunks:

```
Client ←[chunk 1]←[chunk 2]←[chunk 3]←...← Server
```

The client receives data as it's generated, rather than waiting for the entire response to
complete. This reduces latency, memory usage, and provides a better experience for large or
long-running operations.

## Streaming Responses

Use `StreamingResponse` with a generator function:

```python
from ultraf import Application, get
from ultraf.responses import StreamingResponse

app = Application()

@app.get("/stream")
async def stream():
    async def generate():
        for i in range(1000):
            yield f"Data point {i}\n"

    return StreamingResponse(generate(), media_type="text/plain")
```

The generator yields chunks of data that are sent to the client as they're produced.

### With JSON streaming

```python
import json

@app.get("/stream-json")
async def stream_json():
    async def generate():
        for i in range(100):
            yield json.dumps({"index": i, "value": i * 2}) + "\n"

    return StreamingResponse(generate(), media_type="application/json")
```

The client receives each JSON object as a separate line (JSON Lines / NDJSON format).

## Async vs Sync Generators

`StreamingResponse` accepts both async and sync generators:

### Async generator (preferred for I/O operations)

```python
async def generate():
    for url in urls:
        data = await fetch(url)   # async I/O
        yield data

return StreamingResponse(generate(), media_type="application/json")
```

### Sync generator (for CPU-bound work)

```python
def generate():
    for i in range(1000):
        yield compute(i)          # CPU work

return StreamingResponse(generate(), media_type="text/plain")
```

Choose async generators when your generator does I/O (database queries, HTTP requests, file reads),
and sync generators for pure computation.

## Streaming Large Files

Stream files instead of loading them entirely into memory:

```python
from ultraf.responses import StreamingResponse

@app.get("/download/large-file")
async def download_large_file():
    def generate():
        with open("large-file.csv", "rb") as f:
            while chunk := f.read(8192):  # 8KB chunks
                yield chunk

    return StreamingResponse(
        generate(),
        media_type="text/csv",
        headers={"content-disposition": "attachment; filename=large-file.csv"},
    )
```

This streams the file in 8KB chunks, using minimal memory regardless of file size.

### Streaming with FileResponse

For simple file serving, `FileResponse` streams automatically:

```python
from ultraf.responses import FileResponse

@app.get("/download/report")
def download():
    return FileResponse("reports/2026-report.pdf", filename="annual-report.pdf")
```

## Streaming Progress Updates

For long-running operations, stream progress so the client knows what's happening:

```python
import json

@app.post("/process")
async def process():
    async def generate():
        total = 100
        for step in range(total):
            # Do a step of work
            progress = int((step + 1) / total * 100)
            yield json.dumps({"status": "processing", "progress": progress}) + "\n"
            await asyncio.sleep(0.05)  # Simulate work
        yield json.dumps({"status": "complete", "progress": 100}) + "\n"

    return StreamingResponse(generate(), media_type="application/json")
```

The client receives progress updates in real time:

```
{"status": "processing", "progress": 1}
{"status": "processing", "progress": 2}
...
{"status": "complete", "progress": 100}
```

## Streaming Best Practices

### Use appropriate chunk sizes

- **Text data**: 1KB–8KB chunks are usually optimal
- **Binary data**: 8KB–64KB chunks for file streaming
- Too small: overhead from many small writes
- Too large: memory pressure and poor client-side progress

### Set the correct media type

| Use case | Media type |
| --- | --- |
| JSON lines | `application/json` or `application/x-ndjson` |
| CSV | `text/csv` |
| Plain text | `text/plain` |
| Binary file | `application/octet-stream` |

### Handle client disconnections

If the client disconnects mid-stream, the generator should stop to avoid wasted work:

```python
async def generate():
    for item in items:
        try:
            yield process(item)
        except GeneratorExit:
            # Client disconnected — stop generating
            break
```

### Don't block the event loop

In async generators, never use blocking I/O. Use `async` versions of file/database operations:

```python
async def generate():
    async with db.connect() as conn:
        async for row in conn.stream("SELECT * FROM large_table"):
            yield format_row(row)
```

### Use StreamingResponse for Server-Sent Events

For one-way server-to-client real-time updates, use `SSEResponse` instead of raw streaming. See
[Server-Sent Events](server-sent-events.md).

## Summary

- Use `StreamingResponse` with a generator to send data progressively
- Async generators for I/O work, sync generators for CPU work
- Stream large files in chunks to minimize memory usage
- Stream progress updates for long-running operations
- Set appropriate chunk sizes and media types
- Handle client disconnections gracefully
- Don't block the event loop in async generators

See [Server-Sent Events](server-sent-events.md) for structured one-way streaming, and [Response Handling](response-handling.md) for other response types.
