import asyncio
from ultraf.responses import StreamingResponse

def test_streaming_body():
    async def chunks():
        yield b"a"
        yield b"b"
    response = StreamingResponse(chunks())
    sent = []
    async def send(message):
        sent.append(message)
    asyncio.run(response({}, None, send))
    assert b"".join(message.get("body", b"") for message in sent) == b"ab"
