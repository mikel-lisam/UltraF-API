"""Async connection pool with deterministic cleanup."""
from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from .connection import Connection
from .engine import Engine


class ConnectionPool:
    def __init__(self, url: str = "sqlite:///:memory:", size: int = 5, **kwargs) -> None:
        if size < 1:
            raise ValueError("Connection pool size must be at least 1")
        self.engine = Engine(url, **kwargs)
        self.size = size
        self._closed = False
        self._condition = asyncio.Condition()
        self._close_lock = asyncio.Lock()
        self._available: list[Connection] = []
        self._all_connections: list[Connection] = []
        # SQLite's plain :memory: database is one connection, not N isolated
        # databases.  Only one connection is available, so checkouts serialize.
        connection_count = 1 if self.engine._is_memory else size
        for _ in range(connection_count):
            connection = self.engine.connect()
            self._all_connections.append(connection)
            self._available.append(connection)

    @asynccontextmanager
    async def acquire(self) -> AsyncIterator[Connection]:
        async with self._condition:
            await self._condition.wait_for(
                lambda: self._closed or bool(self._available)
            )
            if self._closed:
                raise RuntimeError("Connection pool is closed")
            connection = self._available.pop()
        try:
            yield connection
        finally:
            should_close = False
            async with self._condition:
                if self._closed:
                    should_close = True
                else:
                    self._available.append(connection)
                    self._condition.notify()
            if should_close:
                await connection.close()

    async def close(self) -> None:
        # Serialize close calls so a concurrent caller does not return before
        # the first caller has finished closing the connections.
        async with self._close_lock:
            async with self._condition:
                if self._closed:
                    return
                self._closed = True
                connections = list(self._all_connections)
                self._available.clear()
                self._all_connections.clear()
                # Waiting acquirers must wake up and observe the closed state.
                self._condition.notify_all()
            for connection in connections:
                await connection.close()


__all__ = ["ConnectionPool"]
