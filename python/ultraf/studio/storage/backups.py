"""SQLite backup helpers."""
import contextlib
import os
import shutil
import sqlite3
from pathlib import Path

_SQLITE_HEADER = b"SQLite format 3\x00"


def _checkpoint(store) -> None:
    """Fold the WAL into the main database file before copying it.

    Without this, recently committed rows may exist only in the ``-wal``
    sidecar and a backup made from the main file alone would silently
    miss them.
    """
    with contextlib.suppress(Exception):
        store.connection.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()


def _validate_sqlite_file(source: Path) -> None:
    """Refuse to restore anything that is not a SQLite database file."""
    with source.open("rb") as handle:
        header = handle.read(16)
    if header != _SQLITE_HEADER:
        raise ValueError(f"Not a SQLite database backup: {source.name}")


class StudioBackups:
    def __init__(self, store) -> None:
        self.store = store

    def create(self, destination: str | Path) -> str:
        destination = Path(destination)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if self.store.path == ":memory:":
            target = sqlite3.connect(destination)
            try:
                self.store.connection.backup(target)
            finally:
                target.close()
        else:
            _checkpoint(self.store)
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

        The source must be a genuine SQLite database (verified by header
        before anything is touched).  For an in-memory store the source is
        copied into the live connection.  For a file-backed store the live
        connection is closed, the database file is replaced atomically, and
        the store reconnects — a restore never leaves a half-written or
        half-open database behind.
        """
        source = Path(source)
        if not source.is_file():
            raise FileNotFoundError(f"Backup file does not exist: {source}")
        _validate_sqlite_file(source)
        target_store = store or self.store
        if target_store.path == ":memory:":
            source_conn = sqlite3.connect(f"file:{source}?mode=ro", uri=True)
            try:
                target_store.connection.backup(source_conn)
            finally:
                source_conn.close()
        else:
            temp = Path(str(target_store.path) + ".restore.tmp")
            lock = getattr(target_store, "_lock", None)
            with lock if lock is not None else contextlib.nullcontext():
                _checkpoint(target_store)
                target_store.connection.close()
                try:
                    shutil.copy2(source, temp)
                    os.replace(temp, target_store.path)
                except BaseException:
                    temp.unlink(missing_ok=True)
                    target_store.reopen()
                    raise
                # Stale journal sidecars belong to the replaced database;
                # replaying them would undo the restore.
                for suffix in ("-wal", "-shm"):
                    Path(str(target_store.path) + suffix).unlink(missing_ok=True)
                target_store.reopen()
        return str(source)
