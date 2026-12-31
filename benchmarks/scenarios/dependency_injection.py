import asyncio

from ultraf.dependencies.injection import resolve_dependency
from ultraf.requests import Request


async def dependency():
    return {"id": 1}

def run():
    return asyncio.run(resolve_dependency(dependency, Request()))
