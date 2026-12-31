"""Database test helpers."""
from contextlib import asynccontextmanager


@asynccontextmanager
async def transaction(connection):
    await connection.begin()
    try:
        yield connection
        await connection.commit()
    except Exception:
        await connection.rollback()
        raise
