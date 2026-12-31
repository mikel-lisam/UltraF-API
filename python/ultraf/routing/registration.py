"""Application route registration helpers."""
def register_routes(app, router) -> None:
    app.router.include_router(router)

__all__ = ["register_routes"]
