"""SQLite migration runner."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class Migration:
    version: str
    up: str
    down: str = ""


class MigrationRunner:
    def __init__(self, connection) -> None:
        self.connection = connection

    async def setup(self) -> None:
        await self.connection.execute(
            "CREATE TABLE IF NOT EXISTS ultraf_migrations "
            "(version TEXT PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)"
        )

    async def apply(self, migration: Migration) -> None:
        await self.setup()
        existing = await self.connection.fetchone(
            "SELECT version FROM ultraf_migrations WHERE version = ?",
            (migration.version,),
        )
        if existing:
            return
        await self.connection.begin()
        try:
            if hasattr(self.connection, "executescript"):
                await self.connection.executescript(migration.up)
            else:
                await self.connection.execute(migration.up)
            await self.connection.execute(
                "INSERT INTO ultraf_migrations(version) VALUES (?)",
                (migration.version,),
            )
            await self.connection.commit()
        except Exception:
            await self.connection.rollback()
            raise

    async def apply_directory(self, directory: str | Path) -> None:
        path = Path(directory)
        if not path.is_dir():
            raise FileNotFoundError(f"Migration directory does not exist: {path}")
        migrations = sorted(path.glob("*.sql"), key=lambda item: item.name)
        versions: set[str] = set()
        for migration_path in migrations:
            if migration_path.stem in versions:
                raise ValueError(f"Duplicate migration version: {migration_path.stem}")
            versions.add(migration_path.stem)
            await self.apply(Migration(migration_path.stem, migration_path.read_text()))


__all__ = ["Migration", "MigrationRunner"]
