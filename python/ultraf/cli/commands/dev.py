"""Development server command."""
import os


def run(
    location: str = "main:app",
    host: str = "127.0.0.1",
    port: int = 8000,
    reload: bool = False,
    log_level: str = "info",
    studio: bool = True,
) -> None:
    from ...server import run_sync
    from ..diagnostics import load_app

    # Auto-mount the Studio for development.  The environment variable is
    # read by Application itself, so reload/worker child processes mount it
    # too.  --no-studio (or ULTRAF_STUDIO=0) disables this.
    if studio:
        os.environ.setdefault("ULTRAF_STUDIO", "development")
    else:
        os.environ["ULTRAF_STUDIO"] = "0"
    print(f"Starting UltraF on http://{host}:{port} (reload={reload})")
    if studio:
        print(f"Studio available at http://{host}:{port}/studio")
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
