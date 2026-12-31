"""Application startup helpers."""
async def startup(app) -> None:
    await app.startup()

async def serve(app, host: str = "127.0.0.1", port: int = 8000) -> None:
    from .runner import run
    await run(app, host=host, port=port)
