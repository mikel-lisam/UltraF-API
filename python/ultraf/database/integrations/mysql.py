"""Optional MySQL integration metadata."""
from __future__ import annotations

import importlib.util


class MySQLIntegration:
    def __init__(self, connection=None, **kwargs) -> None:
        self.connection = connection
        self.options = kwargs

    def available(self) -> bool:
        return (
            importlib.util.find_spec("pymysql") is not None
            or importlib.util.find_spec("mysql") is not None
        )


__all__ = ["MySQLIntegration"]
