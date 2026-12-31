"""SQLite backup helpers."""
import os
import shutil
import sqlite3
from pathlib import Path


class StudioBackups:
    def __init__(self, store) -> None:
        self.store = store

    def create(self, destination: str | Path) -> str:
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if self.store.path == ":memory:":
            self.store.connection.backup(sqlite3.connect(destination))
        else:
            # Write to a temp file and rename atomically so a failed or
            # interrupted copy never leaves a partial backup behind.
            temp = destination.with_name(destination.name + ".tmp")
            try:
                shutil.copy2(self.store.path, temp)
                os.replace(temp, destination)
            except BaseException:
                temp.unlink(missing_ok=True)
                raise
        return str(destination)
