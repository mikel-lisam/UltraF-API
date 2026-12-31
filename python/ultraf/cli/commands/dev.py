"""Development server command."""


def run(
    location: str = "main:app",
    host: str = "127.0.0.1",
    port: int = 8000,
    reload: bool = False,
    log_level: str = "info",
) -> None:
    from ..diagnostics import load_app
    from ...server import run_sync

    print(f"Starting UltraF on http://{host}:{port} (reload={reload})")
    app = None if reload else load_app(location)
    run_sync(
        app,
        host,
        port,
        reload=reload,
        location=location,
        log_level=log_level,
    )


__all__ = ["run"]
