"""Database engine factory with correct SQLite connection lifetime."""
from __future__ import annotations

import threading

from .connection import Connection


class Engine:
    def __init__(self, url: str = "sqlite:///:memory:", **kwargs) -> None:
        self.url = url
        self.kwargs = kwargs
        self._memory_connection: Connection | None = None
        self._execute_connection: Connection | None = None
        self._lock = threading.RLock()

    @property
    def _is_memory(self) -> bool:
        return self.url in {":memory:", "sqlite:///:memory:", "sqlite://:memory:"}

    def connect(self) -> Connection:
        """Return a connection owned by the caller, except for shared memory.

        Plain SQLite :memory: databases are private to one connection.  Reuse
        that connection for the engine lifetime instead of creating a new,
        empty database for every query.  File-backed connections remain
        independent and can be closed with release().
        """
        if not self._is_memory:
            return Connection(self.url, **self.kwargs)
        with self._lock:
            if self._memory_connection is None or self._memory_connection.closed:
                self._memory_connection = Connection(self.url, **self.kwargs)
            return self._memory_connection

    async def execute(self, query: str, params=()):
        """Execute on a managed connection and return a live cursor.

        File-backed Engine.execute calls use a dedicated connection retained
        until dispose(); closing it immediately would invalidate a RETURNING
        cursor.  Use connect()/release() for short-lived independent cursors.
        """
        with self._lock:
            if self._is_memory:
                connection = self.connect()
            else:
                if self._execute_connection is None or self._execute_connection.closed:
                    self._execute_connection = Connection(self.url, **self.kwargs)
                connection = self._execute_connection
        return await connection.execute(query, params)

    async def release(self, connection: Connection) -> None:
        """Release a connection without destroying an engine-owned one."""
        with self._lock:
            managed = connection is self._memory_connection or connection is self._execute_connection
        if not managed:
            await connection.close()

    async def dispose(self) -> None:
        with self._lock:
            connections = [self._memory_connection, self._execute_connection]
            self._memory_connection = None
            self._execute_connection = None
        closed: set[int] = set()
        for connection in connections:
            if connection is not None and id(connection) not in closed:
                closed.add(id(connection))
                await connection.close()


__all__ = ["Engine"]
