"""Optional SQLite integration metadata."""
from __future__ import annotations

import importlib.util


class SQLiteIntegration:
    def __init__(self, connection=None, **kwargs) -> None:
        self.connection = connection
        self.options = kwargs

    def available(self) -> bool:
        return importlib.util.find_spec("sqlite3") is not None


__all__ = ["SQLiteIntegration"]
