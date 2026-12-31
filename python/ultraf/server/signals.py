"""Signal handling for server processes."""
import signal


def install_signal_handlers(loop, shutdown_callback) -> None:
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, lambda: asyncio_create_task(shutdown_callback()))
        except (NotImplementedError, RuntimeError):
            signal.signal(sig, lambda *_: shutdown_callback())

def asyncio_create_task(callback):
    import asyncio
    return asyncio.create_task(callback)
