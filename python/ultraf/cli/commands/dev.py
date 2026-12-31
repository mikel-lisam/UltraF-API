"""Development server command."""
def run(location: str = "main:app", host: str = "127.0.0.1", port: int = 8000, reload: bool = False) -> None:
    from ..diagnostics import load_app
    from ...server import run_sync
    app = load_app(location)
    print(f"Starting UltraF on http://{host}:{port} (reload={reload})")
    run_sync(app, host, port)
