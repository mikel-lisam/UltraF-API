"""Application factory helpers."""
from .app import Application

def create_app(**kwargs) -> Application:
    return Application(**kwargs)

app = create_app()
