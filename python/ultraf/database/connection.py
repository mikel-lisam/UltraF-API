"""Async-friendly, thread-safe SQLite connection wrapper."""
from __future__ import annotations

import asyncio
import sqlite3
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any


def _sql_statements(script: str) -> Iterator[str]:
    """Split SQLite scripts without breaking quoted semicolons."""
    buffer = ""
    for character in script:
        buffer += character
        if character == ";" and sqlite3.complete_statement(buffer):
            statement = buffer.strip()
            if statement:
                yield statement
            buffer = ""
    if buffer.strip():
        if not sqlite3.complete_statement(buffer + ";"):
            raise ValueError("Incomplete SQL statement in migration")
        yield buffer.strip()


class Connection:
    def __init__(self, database: str = ":memory:", **kwargs) -> None:
        if database.startswith("sqlite:///"):
            database = database[len("sqlite:///"):]
        elif database.startswith("sqlite://"):
            database = database[len("sqlite://"):]
        elif "://" in database:
            raise ValueError("Only SQLite database URLs are supported by Connection")
        if not database:
            raise ValueError("SQLite database path must not be empty")
        self.database = database
        if database != ":memory:":
            Path(database).expanduser().parent.mkdir(parents=True, exist_ok=True)
            database = str(Path(database).expanduser())
        self.raw = sqlite3.connect(database, check_same_thread=False, **kwargs)
        self.raw.row_factory = sqlite3.Row
        self._transaction = False
        self._closed = False
        self._lock = threading.RLock()

    @property
    def closed(self) -> bool:
        return self._closed

    def _ensure_open(self) -> None:
        if self._closed:
            raise sqlite3.ProgrammingError("Cannot operate on a closed database connection")

    async def execute(self, query: str, params=()):
        """Execute SQL and return a cursor.

        Statements without a result set retain the original auto-commit
        behavior.  Result-set statements (including INSERT ... RETURNING) are
        committed by fetchone/fetchall after their cursor has been closed.
        """

        def operation():
            with self._lock:
                self._ensure_open()
                cursor = self.raw.execute(query, params)
                try:
                    if not self._transaction and cursor.description is None:
                        self.raw.commit()
                except Exception:
                    cursor.close()
                    raise
                return cursor

        return await asyncio.to_thread(operation)

    def _fetch(self, cursor: sqlite3.Cursor, *, all_rows: bool):
        with self._lock:
            try:
                self._ensure_open()
                rows = cursor.fetchall() if all_rows else cursor.fetchone()
            finally:
                # A cursor must not outlive its helper call.  In particular,
                # this finalizes INSERT ... RETURNING before the commit.
                cursor.close()
            if not self._transaction:
                self.raw.commit()
            return rows

    async def executescript(self, script: str) -> None:
        """Execute a multi-statement script while preserving transactions."""
        statements = list(_sql_statements(script))

        def operation() -> None:
            with self._lock:
                self._ensure_open()
                for statement in statements:
                    self.raw.execute(statement)
                if not self._transaction:
                    self.raw.commit()

        await asyncio.to_thread(operation)

    async def fetchone(self, query: str, params=()):
        cursor = await self.execute(query, params)
        return await asyncio.to_thread(self._fetch, cursor, all_rows=False)

    async def fetchall(self, query: str, params=()):
        cursor = await self.execute(query, params)
        return await asyncio.to_thread(self._fetch, cursor, all_rows=True)

    async def begin(self) -> None:
        def operation() -> None:
            with self._lock:
                self._ensure_open()
                if not self._transaction:
                    if not self.raw.in_transaction:
                        self.raw.execute("BEGIN")
                    self._transaction = True

        await asyncio.to_thread(operation)

    async def commit(self) -> None:
        def operation() -> None:
            with self._lock:
                self._ensure_open()
                self.raw.commit()
                self._transaction = False

        await asyncio.to_thread(operation)

    async def rollback(self) -> None:
        def operation() -> None:
            with self._lock:
                self._ensure_open()
                self.raw.rollback()
                self._transaction = False

        await asyncio.to_thread(operation)

    async def close(self) -> None:
        def operation() -> None:
            with self._lock:
                if not self._closed:
                    self.raw.close()
                    self._closed = True
                    self._transaction = False

        await asyncio.to_thread(operation)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.raw, name)


__all__ = ["Connection"]
