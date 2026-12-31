import asyncio

from ultraf.responses import StreamingResponse


async def consume():
    async def chunks():
        yield b"a"
        yield b"b"
    response = StreamingResponse(chunks())
    sent = []
    async def send(message):
        sent.append(message)
    await response({}, None, send)
    return sent

def run():
    return asyncio.run(consume())
