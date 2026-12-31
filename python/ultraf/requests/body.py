"""Request body helpers."""
import json

async def read_json(request):
    body = await request.body()
    return json.loads(body) if body else None

async def read_text(request) -> str:
    return (await request.body()).decode("utf-8", errors="replace")
