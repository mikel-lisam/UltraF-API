from ultraf import Application, WebSocket

app = Application(title="WebSocket example")


@app.websocket_route("/ws/echo")
async def echo(ws: WebSocket):
    await ws.accept()
    async for text in ws.iter_text():
        await ws.send_text(f"Echo: {text}")


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    from ultraf.server import run_sync

    run_sync(app)
