from contextlib import asynccontextmanager


@asynccontextmanager
async def transaction(connection):
    await connection.begin()
    try:
        yield connection
    except Exception:
        await connection.rollback()
        raise
    else:
        await connection.commit()

class Transaction:
    def __init__(self, connection) -> None:
        self.connection = connection

    async def __aenter__(self):
        await self.connection.begin()
        return self.connection

    async def __aexit__(self, exc_type, exc, tb):
        if exc_type:
            await self.connection.rollback()
        else:
            await self.connection.commit()
