# WebSockets

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF supports ASGI WebSocket endpoints alongside HTTP routes. Handlers are
plain async functions that receive a `WebSocket` object; connections are
dispatched when a WebSocket scope arrives for a registered path. The Studio's
**Realtime Lab** can be used to test endpoints interactively.

## Table of Contents

- [Registering endpoints](#registering-endpoints)
- [The WebSocket object](#the-websocket-object)
- [Connection lifecycle](#connection-lifecycle)
- [Sending and receiving messages](#sending-and-receiving-messages)
- [Authentication and origin checks](#authentication-and-origin-checks)
- [Testing with the Studio](#testing-with-the-studio)

## Registering endpoints

Use `@app.websocket_route(path)` (paths may contain `{param}` segments):

```python
from ultraf import Application, WebSocket

app = Application()

@app.websocket_route("/ws/echo/{room}")
async def echo(ws: WebSocket):
    await ws.accept()
    async for text in ws.iter_text():
        await ws.send_text(f"[{ws.path_params['room']}] {text}")
```

Alternatively, mark a function with `@ultraf.websocket(path)` and register it
explicitly with `app.add_websocket_route(handler)`.

Requests to unregistered paths are closed with code `1008`. If a handler
raises, the connection is closed with code `1011` (after logging the error).

## The WebSocket object

Handlers receive one `WebSocket` argument exposing:

| Attribute | Description |
| --- | --- |
| `ws.path_params` | Path parameters captured from `{param}` segments |
| `ws.query_params` | Query string as a `dict[str, str]` |
| `ws.headers` | Request headers (lower-cased names) |
| `ws.client` | Client `(host, port)` or `None` |
| `ws.state` | Per-connection mutable dict |
| `ws.path`, `ws.url` | Request path / reconstructed URL |

## Connection lifecycle

```
Client connects → accept() → [message exchange] → client disconnects → cleanup
```

Always call `await ws.accept()` to complete the handshake (the send/receive
helpers accept automatically on first use). When the client disconnects,
iteration ends cleanly and the `receive_*` methods raise
`WebSocketDisconnect` (from `ultraf.websockets`) with a `.code` attribute:

```python
from ultraf import WebSocket
from ultraf.websockets import WebSocketDisconnect

@app.websocket_route("/ws")
async def handler(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            message = await ws.receive_json()
            await ws.send_json({"echo": message})
    except WebSocketDisconnect as exc:
        print(f"client left with code {exc.code}")
    finally:
        await ws.close(code=1000)
```

Common close codes: `1000` normal, `1001` going away, `1008` policy
violation (used for unknown routes and rejected handshakes), `1011` internal
error (handler raised).

## Sending and receiving messages

```python
await ws.send_text("Hello, client!")    # Plain text
await ws.send_json({"type": "update"}) # JSON
await ws.send_bytes(b"\x00\x01\x02")     # Binary data

text = await ws.receive_text()
payload = await ws.receive_json()
data = await ws.receive_bytes()
async for text in ws.iter_text(): ...   # until disconnect
async for payload in ws.iter_json(): ...
```

To broadcast, track live sockets yourself:

```python
clients: set[WebSocket] = set()

@app.websocket_route("/ws/chat")
async def chat(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        async for text in ws.iter_text():
            for client in list(clients):
                await client.send_text(text)
    finally:
        clients.discard(ws)
```

## Authentication and origin checks

Browser WebSocket APIs cannot set custom headers, so tokens are usually
passed via the query string or cookies. Reject before `accept()` by closing
with `1008`:

```python
@app.websocket_route("/ws")
async def handler(ws: WebSocket):
    token = ws.query_params.get("token")
    if not token or not verify_token(token):
        await ws.close(code=1008, reason="Invalid token")
        return
    origin = ws.headers.get("origin", "")
    if origin and origin not in ALLOWED_ORIGINS:
        await ws.close(code=1008, reason="Origin not allowed")
        return
    await ws.accept()
    ...
```

Note: HTTP middleware does not currently run for WebSocket scopes — perform
auth/origin checks inside the handler as above.

## Testing with the Studio

The **UltraF Studio Realtime Lab** provides a built-in WebSocket testing tool:

1. Open the Studio at `/studio`
2. Navigate to **Realtime Lab**
3. Enter the WebSocket URL (e.g., `/ws/echo`)
4. Click **Connect** — the status changes only after the handshake succeeds
5. Send messages and inspect received messages in real time

Typed Python tests can drive a handler directly through the ASGI interface
with a fake `receive`/`send` pair, as in `tests/studio/test_websocket_support.py`.

See [Studio Overview](studio.md) for more on the Realtime Lab, and
[Streaming](streaming.md) for related streaming concepts.
