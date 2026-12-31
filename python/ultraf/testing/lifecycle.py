from contextlib import asynccontextmanager


@asynccontextmanager
async def test_lifespan(app):
    await app.startup()
    try:
        yield app
    finally:
        await app.shutdown()
