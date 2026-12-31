"""SQLite migration runner."""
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
        await self.connection.execute("CREATE TABLE IF NOT EXISTS ultraf_migrations (version TEXT PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)")

    async def apply(self, migration: Migration) -> None:
        await self.setup()
        existing = await self.connection.fetchone("SELECT version FROM ultraf_migrations WHERE version = ?", (migration.version,))
        if existing:
            return
        await self.connection.begin()
        try:
            await self.connection.execute(migration.up)
            await self.connection.execute("INSERT INTO ultraf_migrations(version) VALUES (?)", (migration.version,))
            await self.connection.commit()
        except Exception:
            await self.connection.rollback()
            raise

    async def apply_directory(self, directory: str | Path) -> None:
        for path in sorted(Path(directory).glob("*.sql")):
            await self.apply(Migration(path.stem, path.read_text()))
