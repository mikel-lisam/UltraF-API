"""Database engine factory."""
from .connection import Connection

class Engine:
    def __init__(self, url: str = "sqlite:///:memory:", **kwargs) -> None:
        self.url = url
        self.kwargs = kwargs

    def connect(self) -> Connection:
        return Connection(self.url, **self.kwargs)

    async def execute(self, query: str, params=()):
        connection = self.connect()
        try:
            return await connection.execute(query, params)
        finally:
            await connection.close()

    async def dispose(self) -> None:
        return None
