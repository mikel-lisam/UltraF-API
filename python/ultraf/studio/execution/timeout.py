import asyncio


async def with_timeout(awaitable, seconds: float):
    return await asyncio.wait_for(awaitable, timeout=seconds)

class Timeout:
    def __init__(self, seconds: float) -> None:
        self.seconds = seconds

    async def __aenter__(self):
        self.task = asyncio.current_task()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False
