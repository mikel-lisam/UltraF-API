"""Graceful shutdown helpers."""
async def shutdown(app) -> None:
    await app.shutdown()

async def wait_for_shutdown(event) -> None:
    await event.wait()
