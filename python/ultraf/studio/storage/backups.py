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

    def restore(self, source: str | Path, store=None) -> str:
        """Restore Studio storage from a backup file.

        For a file-backed store the SQLite file is copied over the live
        database (atomically, via a temp file) so a restore never leaves a
        corrupted half-written state.  For an in-memory store the source
        database is copied into the live connection.
        """
        source = Path(source)
        if not source.is_file():
            raise FileNotFoundError(f"Backup file does not exist: {source}")
        target_store = store or self.store
        if target_store.path == ":memory:":
            source_conn = sqlite3.connect(source)
            try:
                target_store.connection.backup(source_conn)
            finally:
                source_conn.close()
        else:
            temp = Path(str(target_store.path) + ".restore.tmp")
            try:
                shutil.copy2(source, temp)
                os.replace(temp, target_store.path)
            except BaseException:
                temp.unlink(missing_ok=True)
                raise
        return str(source)
