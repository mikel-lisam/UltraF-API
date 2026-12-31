"""Database commands."""
def run(location: str = "main:app", command: str = "migrate") -> None:
    from ..diagnostics import load_app
    app = load_app(location)
    print(f"Database command {command!r} prepared for {app.title}")
