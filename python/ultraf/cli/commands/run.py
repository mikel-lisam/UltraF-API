"""Production server command."""
def run(location: str = "main:app", host: str = "0.0.0.0", port: int = 8000, workers: int = 1) -> None:
    from ..diagnostics import load_app
    from ...server import run_sync
    app = load_app(location)
    run_sync(app, host, port)
