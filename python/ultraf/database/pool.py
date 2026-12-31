"""Simple connection pool."""
import asyncio
from contextlib import asynccontextmanager
from .engine import Engine
from .connection import Connection

class ConnectionPool:
    def __init__(self, url: str = "sqlite:///:memory:", size: int = 5, **kwargs) -> None:
        self.engine = Engine(url, **kwargs)
        self.size = size
        self._connections: asyncio.Queue[Connection] = asyncio.Queue(maxsize=size)
        for _ in range(size):
            self._connections.put_nowait(self.engine.connect())

    @asynccontextmanager
    async def acquire(self):
        connection = await self._connections.get()
        try:
            yield connection
        finally:
            await self._connections.put(connection)

    async def close(self) -> None:
        while not self._connections.empty():
            connection = self._connections.get_nowait()
            await connection.close()
