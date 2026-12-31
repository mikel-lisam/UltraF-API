"""List application routes."""
def run(location: str = "main:app") -> None:
    from ..diagnostics import load_app
    app = load_app(location)
    for route in app.routes:
        print(f"{','.join(sorted(route.methods)):12} {route.path}  {route.name}")
