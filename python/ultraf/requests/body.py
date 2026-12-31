"""Request body helpers."""
import json
from typing import Any

from .request import Request


async def read_json(request: Request) -> Any:
    body = await request.body()
    return json.loads(body) if body else None

async def read_text(request: Request) -> str:
    return (await request.body()).decode("utf-8", errors="replace")
