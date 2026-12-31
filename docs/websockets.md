# WebSockets

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

WebSockets enable real-time, bidirectional communication between clients and servers. UltraF
provides a complete WebSocket implementation with connection management, message handling, and
the Studio's Realtime Lab for testing connections.

## Table of Contents

- [WebSocket Overview](#websocket-overview)
- [WebSocket Endpoints](#websocket-endpoints)
- [Connection Lifecycle](#connection-lifecycle)
- [Sending and Receiving Messages](#sending-and-receiving-messages)
- [WebSocket Middleware](#websocket-middleware)
- [Authentication](#authentication)
- [Testing with the Studio](#testing-with-the-studio)

## WebSocket Overview

WebSockets differ from HTTP: once established, the connection stays open, allowing both the
client and server to send messages at any time. This makes them ideal for:

- Real-time dashboards and live updates
- Chat applications
- Collaborative editing
- Push notifications
- Game servers

UltraF's WebSocket support includes:

- The `@app.websocket` decorator for endpoints
- `WebSocketResponse` for sending messages
- Connection lifecycle management
- Origin and auth checks
- The Studio Realtime Lab for testing

## WebSocket Endpoints

Register a WebSocket endpoint with the `@app.websocket` decorator:

```python
from ultraf import Application, websocket

app = Application()

@app.websocket("/ws/chat")
async def chat_socket(socket):
    # The socket object represents the WebSocket connection
    await socket.accept()
    await socket.send_json({"type": "joined", "message": "Welcome to the chat"})

    # Receive messages in a loop
    while True:
        message = await socket.receive()
        if message is None:
            break  # Client disconnected
        await socket.send_json({"type": "echo", "message": message})
```

### Connection setup

The `socket` object (a `WebSocketResponse`) is the WebSocket connection. Always call
`accept()` to complete the handshake:

```python
@app.websocket("/ws")
async def echo_socket(socket):
    await socket.accept()          # Complete the WebSocket handshake
    await socket.send_text("Connected!")

    while True:
        message = await socket.receive_text()
        await socket.send_text(f"Echo: {message}")
```

## Connection Lifecycle

```
Client connects → accept() → [message exchange loop] → client disconnects → cleanup
```

### Accepting the connection

```python
@app.websocket("/ws")
async def ws_handler(socket):
    await socket.accept()
    # Connection is now established
```

### Detecting disconnection

`receive()` returns `None` when the client disconnects:

```python
@app.websocket("/ws")
async def ws_handler(socket):
    await socket.accept()
    try:
        while True:
            message = await socket.receive_json()
            if message is None:
                break
            await handle_message(socket, message)
    finally:
        await socket.close()
        # Cleanup: remove from connected clients, etc.
```

### Closing the connection

```python
await socket.close(code=1000, reason="Normal closure")
```

| Close code | Meaning |
| --- | --- |
| `1000` | Normal closure |
| `1001` | Going away (browser navigation) |
| `1003` | Unsupported data |
| `1008` | Policy violation |
| `1011` | Server error |

## Sending and Receiving Messages

### Sending messages

```python
await socket.send_text("Hello, client!")           # Plain text
await socket.send_json({"type": "update", "data": 42})  # JSON
await socket.send_bytes(b"\x00\x01\x02")            # Binary data
```

### Receiving messages

```python
message = await socket.receive_text()     # Plain text
message = await socket.receive_json()     # JSON
message = await socket.receive_bytes()    # Binary
message = await socket.receive()          # Raw message (text or bytes)
```

### Broadcasting to multiple clients

Track connected clients and broadcast messages to all of them:

```python
connected: set[WebSocketResponse] = set()

@app.websocket("/ws/chat")
async def chat_socket(socket):
    await socket.accept()
    connected.add(socket)
    try:
        while True:
            message = await socket.receive_json()
            # Broadcast to all connected clients
            for client in connected:
                await client.send_json({"type": "message", "data": message})
    finally:
        connected.remove(socket)
        await socket.close()
```

## WebSocket Middleware

Middleware applies to WebSocket connections just like HTTP requests:

```python
async def ws_auth_middleware(socket, call_next):
    token = socket.headers.get("authorization")
    if not token or not verify_token(token):
        await socket.close(code=1008, reason="Authentication required")
        return
    socket.state.user = verify_token(token)
    return await call_next(socket)

app.middleware.add(ws_auth_middleware)
```

## Authentication

Always authenticate WebSocket connections. Browser WebSocket APIs don't support custom headers,
so pass the token via the query string or cookie:

### Query string authentication

```python
@app.websocket("/ws")
async def ws_handler(socket):
    token = socket.query.get("token")
    user = verify_token(token)
    if user is None:
        await socket.close(code=1008, reason="Invalid token")
        return
    await socket.accept()
    # Now authenticated
```

### Cookie authentication

```python
@app.websocket("/ws")
async def ws_handler(socket):
    token = socket.cookies.get("session")
    user = verify_session(token)
    if user is None:
        await socket.close(code=1008, reason="Invalid session")
        return
    await socket.accept()
```

### Origin checks

For browser connections, always verify the origin to prevent cross-site WebSocket hijacking:

```python
ALLOWED_ORIGINS = {"https://myapp.com", "https://app.myapp.com"}

@app.websocket("/ws")
async def ws_handler(socket):
    origin = socket.headers.get("origin", "")
    if origin and origin not in ALLOWED_ORIGINS:
        await socket.close(code=1008, reason="Origin not allowed")
        return
    await socket.accept()
```

## Testing with the Studio

The **UltraF Studio Realtime Lab** provides a built-in WebSocket testing tool:

1. Open the Studio at `/studio`
2. Navigate to **Realtime Lab**
3. Enter the WebSocket URL (e.g., `/ws`)
4. Click **Connect**
5. Send messages and inspect received messages in real time

This is invaluable for debugging WebSocket endpoints without writing a client:

- Verify connection establishment
- Test message send/receive
- Inspect connection status
- Debug authentication flows

See [Studio Overview](studio.md) for more on the Realtime Lab.

## Best Practices

- **Always authenticate** — WebSocket connections are long-lived, making them high-value targets
- **Verify origins** — prevent cross-site WebSocket hijacking
- **Use try/finally** — ensure connections are cleaned up on disconnect
- **Limit message size and rate** — apply the same security limits as HTTP
- **Handle reconnections** — clients should implement reconnect logic with backoff
- **Use JSON for structured messages** — `send_json`/`receive_json` for typed communication

## Summary

- Use `@app.websocket("/path")` to register WebSocket endpoints
- Call `socket.accept()` to complete the handshake
- Receive with `receive_text()`, `receive_json()`, or `receive()`
- Send with `send_text()`, `send_json()`, or `send_bytes()`
- Detect disconnections when `receive()` returns `None`
- Always authenticate and verify origins
- Test with the Studio Realtime Lab

See [Security](security.md) for authentication and origin-checking patterns, and [Streaming](streaming.md) for related streaming concepts.
