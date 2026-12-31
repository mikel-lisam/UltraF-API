"""Application factory helpers."""
from .app import Application


def create_app(**kwargs) -> Application:
    return Application(**kwargs)

__all__ = ["create_app"]
