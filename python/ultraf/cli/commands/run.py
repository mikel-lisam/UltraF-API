"""Production server command."""
import os


def run(
    location: str = "main:app",
    host: str = "0.0.0.0",
    port: int = 8000,
    workers: int = 1,
    log_level: str = "info",
    studio: bool = False,
) -> None:
    from ...server import run_sync
    from ..diagnostics import load_app

    if studio:
        # Production Studio mounts only on explicit opt-in (flag or env);
        # Application reads ULTRAF_STUDIO in every worker process.
        os.environ.setdefault("ULTRAF_STUDIO", "production")

    # Multi-worker and reload modes import the application in each child.
    app = None if workers > 1 else load_app(location)
    run_sync(
        app,
        host,
        port,
        workers=workers,
        location=location,
        log_level=log_level,
    )


__all__ = ["run"]
