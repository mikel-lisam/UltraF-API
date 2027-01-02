"""ASGI WebSocket support.

Handlers are registered with :meth:`Application.add_websocket_route` or the
:meth:`Application.websocket_route` decorator and receive a single
:class:`WebSocket` argument::

    @app.websocket_route("/ws/echo/{room}")
    async def echo(ws: WebSocket):
        await ws.accept()
        async for text in ws.iter_text():
            await ws.send_text(f"[{ws.path_params['room']}] {text}")

When the client disconnects, iteration ends and ``receive_*`` methods raise
:class:`WebSocketDisconnect`.
"""
from __future__ import annotations

import contextlib
import json
from collections.abc import AsyncIterator, Awaitable, Callable
from urllib.parse import parse_qsl


class WebSocketDisconnect(Exception):
    """Raised when the client disconnects a WebSocket."""

    def __init__(self, code: int = 1000, reason: str = "") -> None:
        super().__init__(reason or f"WebSocket disconnected ({code})")
        self.code = code
        self.reason = reason


class WebSocket:
    """One ASGI WebSocket connection."""

    def __init__(
        self,
        scope: dict,
        receive: Callable[[], Awaitable[dict]],
        send: Callable[[dict], Awaitable[None]],
    ) -> None:
        self.scope = scope
        self._receive = receive
        self._send = send
        self.path: str = scope.get("path", "")
        self.query_params: dict[str, str] = dict(
            parse_qsl(scope.get("query_string", b"").decode("latin-1"))
        )
        self.headers: dict[str, str] = {
            key.decode("latin-1").lower(): value.decode("latin-1")
            for key, value in scope.get("headers", [])
        }
        self.path_params: dict[str, str] = {}
        self.client = scope.get("client")
        self.state: dict = {}
        self.subprotocol: str | None = None
        self._accepted = False
        self._closed = False
        self._connect_pending = True
        self._disconnect_code: int | None = None

    @property
    def accepted(self) -> bool:
        return self._accepted

    @property
    def closed(self) -> bool:
        return self._closed

    @property
    def url(self) -> str:
        scheme = "wss" if self.scope.get("scheme") == "https" else "ws"
        host = self.headers.get("host", "")
        query = self.scope.get("query_string", b"").decode("latin-1")
        return f"{scheme}://{host}{self.path}" + (f"?{query}" if query else "")

    async def accept(self, subprotocol: str | None = None) -> None:
        """Accept the connection, consuming the ASGI connect message."""
        if self._accepted:
            return
        if self._closed:
            raise WebSocketDisconnect(self._disconnect_code or 1000)
        if self._connect_pending:
            message = await self._receive()
            self._connect_pending = False
            if message.get("type") == "websocket.disconnect":
                self._closed = True
                self._disconnect_code = int(message.get("code", 1000))
                raise WebSocketDisconnect(self._disconnect_code)
        await self._send(
            {"type": "websocket.accept", "subprotocol": subprotocol, "headers": []}
        )
        self._accepted = True
        self.subprotocol = subprotocol

    async def close(self, code: int = 1000, reason: str = "") -> None:
        """Close the connection (accepting first when necessary)."""
        if self._closed:
            return
        self._closed = True
        if not self._accepted and self._connect_pending:
            # Closing before accept still needs the handshake message drained
            # on strict servers; best-effort consume it.
            with contextlib.suppress(Exception):
                await self._receive()
            self._connect_pending = False
        await self._send({"type": "websocket.close", "code": code, "reason": reason})

    async def _receive_message(self) -> dict:
        if self._closed:
            raise WebSocketDisconnect(self._disconnect_code or 1000)
        message = await self._receive()
        if message.get("type") == "websocket.disconnect":
            self._closed = True
            self._disconnect_code = int(message.get("code", 1000))
            raise WebSocketDisconnect(self._disconnect_code)
        return message

    async def receive(self) -> dict:
        """Receive the next raw ASGI message."""
        await self.accept()
        return await self._receive_message()

    async def receive_text(self) -> str:
        await self.accept()
        message = await self._receive_message()
        if message.get("text") is not None:
            return str(message["text"])
        data = message.get("bytes") or b""
        return data.decode("utf-8", errors="replace")

    async def receive_bytes(self) -> bytes:
        await self.accept()
        message = await self._receive_message()
        if message.get("bytes") is not None:
            return bytes(message["bytes"])
        return str(message.get("text", "")).encode()

    async def receive_json(self):
        return json.loads(await self.receive_text())

    async def send(self, message: dict) -> None:
        """Send a raw ASGI message (accepting first when necessary)."""
        await self.accept()
        await self._send(message)

    async def send_text(self, text: str) -> None:
        await self.send({"type": "websocket.send", "text": text})

    async def send_bytes(self, data: bytes) -> None:
        await self.send({"type": "websocket.send", "bytes": bytes(data)})

    async def send_json(self, data) -> None:
        await self.send_text(json.dumps(data))

    async def iter_text(self) -> AsyncIterator[str]:
        """Yield incoming text messages until the client disconnects."""
        try:
            while True:
                yield await self.receive_text()
        except WebSocketDisconnect:
            return

    async def iter_json(self) -> AsyncIterator:
        """Yield incoming JSON messages until the client disconnects."""
        try:
            while True:
                yield await self.receive_json()
        except WebSocketDisconnect:
            return

    def __aiter__(self) -> AsyncIterator[str]:
        return self.iter_text()


__all__ = ["WebSocket", "WebSocketDisconnect"]
