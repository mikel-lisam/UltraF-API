from ultraf import Application
from ultraf.responses import WebSocketResponse

app = Application(title="WebSocket example")

@app.get("/ws")
def socket_info():
    return WebSocketResponse("WebSocket endpoint ready; connect with your WebSocket client")

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
