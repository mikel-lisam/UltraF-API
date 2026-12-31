import asyncio

from ultraf.dependencies import Depends
from ultraf.requests import Request


async def current_user():
    return {"name": "Ada"}

async def handler(request, user=Depends(current_user)):
    return user

def test_dependency_resolution():
    result = asyncio.run(__import__("ultraf.dependencies.injection", fromlist=["invoke"]).invoke(handler, Request()))
    assert result == {"name": "Ada"}

def test_dependency_cache():
    from ultraf.dependencies import DependencyCache
    cache = DependencyCache()
    assert cache.get_or_compute("x", lambda: 42) == 42
