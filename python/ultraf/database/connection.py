"""Async-friendly SQLite connection wrapper."""
import sqlite3
from pathlib import Path

class Connection:
    def __init__(self, database: str = ":memory:", **kwargs) -> None:
        if database.startswith("sqlite:///"):
            database = database[len("sqlite:///"):]
        elif database.startswith("sqlite://"):
            database = database[len("sqlite://"):]
        self.database = database
        if database != ":memory:":
            Path(database).parent.mkdir(parents=True, exist_ok=True)
        self.raw = sqlite3.connect(database, check_same_thread=False, **kwargs)
        self.raw.row_factory = sqlite3.Row
        self._transaction = False

    async def execute(self, query: str, params=()):
        cursor = self.raw.execute(query, params)
        if not self._transaction:
            self.raw.commit()
        return cursor

    async def fetchone(self, query: str, params=()):
        cursor = await self.execute(query, params)
        return cursor.fetchone()

    async def fetchall(self, query: str, params=()):
        cursor = await self.execute(query, params)
        return cursor.fetchall()

    async def begin(self) -> None:
        if not self._transaction:
            self.raw.execute("BEGIN")
            self._transaction = True

    async def commit(self) -> None:
        self.raw.commit()
        self._transaction = False

    async def rollback(self) -> None:
        self.raw.rollback()
        self._transaction = False

    async def close(self) -> None:
        self.raw.close()

    def __getattr__(self, name):
        return getattr(self.raw, name)
