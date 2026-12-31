"""Database migration and inspection commands."""
from __future__ import annotations

import asyncio
import os
from pathlib import Path


def _engine(app):
    engine = getattr(app, "database", None) or app.state.get("database")
    if engine is None:
        from ultraf.database import Engine

        url = (
            app.config.get("database_url")
            or os.getenv("ULTRAF_DATABASE_URL")
            or os.getenv("DATABASE_URL")
            or "sqlite:///./ultraf.db"
        )
        engine = Engine(url)
        app.state.database = engine
    return engine


def _directory(app, path: str | None) -> Path:
    if path:
        return Path(path).expanduser()
    configured = app.config.get("migrations_path")
    if configured:
        return Path(configured).expanduser()
    return Path.cwd() / "migrations"


async def _run_migrations(app, command: str, directory: str | None) -> None:
    from ...database.migrations import MigrationRunner

    engine = _engine(app)
    if not hasattr(engine, "connect"):
        raise TypeError("The configured database must provide a connect() method")
    connection = engine.connect()
    migrations = MigrationRunner(connection)
    path = _directory(app, directory)
    if not path.is_dir():
        raise FileNotFoundError(f"Migration directory does not exist: {path}")
    try:
        if command in {"status", "check"}:
            await migrations.setup()
            rows = await connection.fetchall(
                "SELECT version FROM ultraf_migrations ORDER BY version"
            )
            applied = {row[0] for row in rows}
            pending = [
                item.stem
                for item in sorted(path.glob("*.sql"))
                if item.stem not in applied
            ]
            print("Applied migrations: " + (", ".join(sorted(applied)) or "none"))
            print("Pending migrations: " + (", ".join(pending) or "none"))
            return
        if command != "migrate":
            raise ValueError(f"Unknown database command: {command}")
        await migrations.apply_directory(path)
        print(f"Database migrations applied from {path}")
    finally:
        release = getattr(engine, "release", None)
        if release is None:
            await connection.close()
        else:
            await release(connection)


def run(
    location: str = "main:app",
    command: str = "migrate",
    directory: str | None = None,
) -> None:
    """Apply pending SQL migrations or inspect migration status.

    Applications can expose ``app.database`` as an engine or put an engine in
    ``app.state.database``.  Plain file-backed SQLite configurations work out
    of the box; other drivers can provide an Engine-compatible connection.
    """
    from ..diagnostics import load_app

    app = load_app(location)
    asyncio.run(_run_migrations(app, command, directory))


__all__ = ["run"]
