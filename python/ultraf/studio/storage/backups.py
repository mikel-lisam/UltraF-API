"""SQLite backup helpers."""
from pathlib import Path
import shutil

class StudioBackups:
    def __init__(self, store) -> None:
        self.store = store

    def create(self, destination: str | Path) -> str:
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if self.store.path == ":memory:":
            self.store.connection.backup(__import__('sqlite3').connect(destination))
        else:
            shutil.copy2(self.store.path, destination)
        return str(destination)
