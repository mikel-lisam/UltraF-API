# Server-Sent Events

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Server-Sent Events (SSE) provide a simple way to push real-time updates from the server to the
client over HTTP. Unlike WebSockets, SSE is one-way (server to client), uses standard HTTP, and
auto-reconnects on connection drops — making it perfect for notifications, live feeds, and progress
updates.

## Table of Contents

- [SSE Overview](#sse-overview)
- [SSE vs WebSockets](#sse-vs-websockets)
- [SSE Responses](#sse-responses)
- [Event Types](#event-types)
- [Streaming Events](#streaming-events)
- [Client-Side Usage](#client-side-usage)
- [Best Practices](#best-practices)

## SSE Overview

SSE sends events from the server to the client over a persistent HTTP connection. The server
keeps the connection open and writes events as they occur:

```
Server → Event 1 → Event 2 → Event 3 → ... (connection stays open)
```

The browser's `EventSource` API handles the connection automatically, including reconnection if
the connection drops.

## SSE vs WebSockets

| Feature | SSE | WebSockets |
| --- | --- | --- |
| **Direction** | Server → Client (one-way) | Bidirectional |
| **Protocol** | Standard HTTP | WebSocket protocol |
| **Reconnection** | Auto (built into EventSource) | Manual |
| **Complexity** | Simple | More complex |
| **Use case** | Notifications, live feeds, progress | Chat, collaborative editing, games |

**Choose SSE when**: you only need server-to-client updates and want simplicity.
**Choose WebSockets when**: you need bidirectional communication. See [WebSockets](websockets.md).

## SSE Responses

Use `SSEResponse` to send events:

```python
from ultraf import Application, get
from ultraf.responses import SSEResponse

app = Application()

@app.get("/events")
async def events():
    async def generate():
        yield SSEResponse.event("started", data="Processing began")
        yield SSEResponse.event("progress", data="25%")
        yield SSEResponse.event("progress", data="50%")
        yield SSEResponse.event("complete", data="Done")

    return SSEResponse(generate())
```

### The event format

Each event is formatted as:

```
event: progress
data: 50%

```

The blank line separates events.

## Event Types

### Default events

Events without a named type use the default `message` event type:

```python
yield SSEResponse.event(data="Hello")
# → data: Hello
```

### Named events

Named events let the client listen for specific event types:

```python
yield SSEResponse.event("update", data={"count": 42})
# → event: update
#   data: {"count": 42}
```

### Event IDs

Set an event ID for tracking and resumption:

```python
yield SSEResponse.event("update", data="Item 1", id="item-1")
```

### Retry intervals

Set how long the client should wait before reconnecting:

```python
yield SSEResponse.retry(5000)  # Reconnect after 5 seconds
```

## Streaming Events

For continuous real-time feeds, stream events indefinitely:

```python
import asyncio

@app.get("/live-feed")
async def live_feed():
    async def generate():
        counter = 0
        while True:
            yield SSEResponse.event("tick", data={"count": counter})
            counter += 1
            await asyncio.sleep(1)

    return SSEResponse(generate())
```

The client receives a `tick` event every second. The connection stays open until the client
closes it or the server stops the generator.

### Streaming with database updates

```python
@app.get("/notifications")
async def notifications():
    async def generate():
        async with db.connect() as conn:
            # Listen for new notification rows
            async for row in conn.listen("notifications"):
                yield SSEResponse.event("notification", data=row)

    return SSEResponse(generate())
```

## Client-Side Usage

The browser's `EventSource` API connects to an SSE endpoint:

```javascript
// JavaScript client
const eventSource = new EventSource("/events");

eventSource.addEventListener("started", (e) => {
    console.log("Started:", e.data);
});

eventSource.addEventListener("progress", (e) => {
    console.log("Progress:", e.data);
});

eventSource.addEventListener("complete", (e) => {
    console.log("Complete:", e.data);
    eventSource.close();
});

eventSource.onerror = (e) => {
    console.error("SSE error:", e);
};
```

The `EventSource` API:
- **Auto-reconnects** if the connection drops
- **Resumes** from the last received event ID (if provided)
- **Dispatches events** by type to registered listeners

### Python client

```python
import requests

response = requests.get("http://localhost:8000/events", stream=True)
for line in response.iter_lines():
    if line:
        print(line.decode())
```

## Best Practices

### Keep events small

SSE events are sent over a single HTTP connection. Keep each event's data small:

```python
yield SSEResponse.event("update", data={"id": 1, "status": "ok"})
# Good — small, focused payload
```

### Set appropriate retry intervals

Control the client's reconnection behavior:

```python
# Tell the client to wait 3 seconds before reconnecting
yield SSEResponse.retry(3000)
```

### Use named events for clarity

Named events make the client code clearer and allow different handlers for different event types:

```python
# Instead of sending everything as "message"
yield SSEResponse.event("notification", data="New message")
yield SSEResponse.event("alert", data="Server overheating")
yield SSEResponse.event("status", data="Backlog cleared")
```

### Handle disconnections

SSE connections can drop. The `EventSource` API reconnects automatically, but your generator
should handle the disconnect gracefully:

```python
async def generate():
    try:
        while True:
            event = await get_next_event()
            yield SSEResponse.event("update", data=event)
    except GeneratorExit:
        # Client disconnected — stop generating
        pass
```

### Use SSE for one-way only

If you need the client to send data back, use [WebSockets](websockets.md) instead. SSE is
designed for server-to-client communication only.

### Don't block the event loop

In async generators, use async I/O for database queries and external API calls:

```python
async def generate():
    async with db.connect() as conn:
        async for row in conn.stream("SELECT * FROM events"):
            yield SSEResponse.event("event", data=row)
            await asyncio.sleep(0.1)
```

## Summary

- Use `SSEResponse` for server-to-client real-time updates over HTTP
- SSE is simpler than WebSockets for one-way communication
- Use named events for typed, clear client handling
- Set event IDs for resumable connections
- Configure retry intervals for reconnection behavior
- The browser `EventSource` API auto-reconnects and dispatches events by type
- Keep events small and don't block the event loop

See [WebSockets](websockets.md) for bidirectional communication, and [Streaming](streaming.md) for general chunked data transfer.
