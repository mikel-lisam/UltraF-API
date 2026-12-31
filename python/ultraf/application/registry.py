"""Named application registry."""
from .app import Application


class ApplicationRegistry:
    def __init__(self) -> None:
        self._applications: dict[str, Application] = {}

    def register(self, name: str, app: Application) -> Application:
        self._applications[name] = app
        return app

    def get(self, name: str) -> Application:
        return self._applications[name]

    def clear(self) -> None:
        self._applications.clear()
