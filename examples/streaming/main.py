import asyncio

from ultraf import Application
from ultraf.responses import SSEResponse, StreamingResponse

app = Application(title="Streaming example")

async def numbers():
    for number in range(1, 6):
        yield f"{number}\n".encode()
        await asyncio.sleep(0.1)

@app.get("/stream")
def stream():
    return StreamingResponse(numbers(), media_type="text/plain")

@app.get("/events")
def events():
    async def event_stream():
        for number in range(1, 4):
            yield f"event: number\ndata: {number}\n\n".encode()
    return SSEResponse(event_stream())

if __name__ == "__main__":
    from ultraf.server import run_sync
    run_sync(app)
