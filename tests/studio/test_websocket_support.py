"""Server-side WebSocket routing/dispatch through the ASGI entry point."""
import asyncio

from ultraf import Application
from ultraf.decorators import websocket as websocket_decorator
from ultraf.websockets import WebSocket


def _run_ws(app, path, incoming):
    sent = []
    queue = list(incoming) + [{"type": "websocket.disconnect", "code": 1000}]

    async def receive():
        return queue.pop(0)

    async def send(message):
        sent.append(message)

    scope = {"type": "websocket", "path": path, "headers": [], "query_string": b""}
    asyncio.run(app(scope, receive, send))
    return sent


def test_websocket_route_decorator_echoes_with_path_params():
    app = Application()

    @app.websocket_route("/ws/echo/{room}")
    async def echo(ws: WebSocket):
        await ws.accept()
        async for text in ws.iter_text():
            await ws.send_text(f"[{ws.path_params['room']}] {text}")

    sent = _run_ws(
        app,
        "/ws/echo/lobby",
        [
            {"type": "websocket.connect"},
            {"type": "websocket.receive", "text": "hello"},
        ],
    )
    assert sent[0]["type"] == "websocket.accept"
    assert {"type": "websocket.send", "text": "[lobby] hello"} in sent


def test_websocket_decorator_registration_and_json_round_trip():
    app = Application()

    @websocket_decorator("/ws/json")
    async def handler(ws: WebSocket):
        payload = await ws.receive_json()
        await ws.send_json({"echo": payload["value"]})

    app.add_websocket_route(handler)
    sent = _run_ws(
        app,
        "/ws/json",
        [
            {"type": "websocket.connect"},
            {"type": "websocket.receive", "text": '{"value": 3}'},
        ],
    )
    assert {"type": "websocket.send", "text": '{"echo": 3}'} in sent


def test_unknown_websocket_path_is_closed():
    app = Application()
    sent = _run_ws(app, "/nope", [{"type": "websocket.connect"}])
    assert sent[0]["type"] == "websocket.close"
    assert sent[0]["code"] == 1008


def test_handler_failure_closes_with_1011():
    app = Application()

    @app.websocket_route("/ws/boom")
    async def boom(ws: WebSocket):
        await ws.accept()
        raise RuntimeError("kaboom")

    sent = _run_ws(app, "/ws/boom", [{"type": "websocket.connect"}])
    assert sent[0]["type"] == "websocket.accept"
    assert sent[-1]["type"] == "websocket.close"
    assert sent[-1]["code"] == 1011
