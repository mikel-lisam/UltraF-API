from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import sqlite3
from pathlib import Path

import pytest

from ultraf.configuration import load_profile, load_settings
from ultraf.database import Connection, ConnectionPool, Engine
from ultraf.database.migrations import Migration, MigrationRunner
from ultraf.security import JWT


def test_file_environment_and_override_precedence(tmp_path, monkeypatch):
    config = tmp_path / "settings.toml"
    config.write_text(
        "[app]\nname = 'file-app'\nport = 8000\ndebug = true\n"
        "[database]\nurl = 'sqlite:///./file.db'\n"
    )
    monkeypatch.setenv("ULTRAF_PORT", "9001")
    monkeypatch.setenv("ULTRAF_DEBUG", "false")
    monkeypatch.setenv("ULTRAF_DATABASE_URL", "sqlite:///./environment.db")
    settings = load_settings(config, port=9002)
    assert settings.app_name == "file-app"
    assert settings.port == 9002
    assert settings.debug is False
    assert settings.database_url == "sqlite:///./environment.db"


def test_production_profile_requires_secrets_and_trusted_hosts(monkeypatch):
    monkeypatch.delenv("ULTRAF_SECRET_KEY", raising=False)
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    root = Path(__file__).parents[2]
    with pytest.raises(ValueError, match="ULTRAF_SECRET_KEY"):
        load_profile("production", root=root)

    monkeypatch.setenv("ULTRAF_SECRET_KEY", "x" * 32)
    monkeypatch.setenv("ULTRAF_TRUSTED_HOSTS", "api.example.com")
    settings = load_profile("production", root=root)
    assert settings.environment == "production"
    assert settings.trusted_hosts == ["api.example.com"]


def test_jwt_rejects_expiration_and_algorithm_confusion():
    tokens = JWT("secret")
    with pytest.raises(ValueError):
        tokens.decode(tokens.encode({"sub": "ada"}, expires_in=-1))

    header = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode()
    payload = base64.urlsafe_b64encode(b'{"sub":"ada"}').rstrip(b"=").decode()
    signing = f"{header}.{payload}"
    signature = base64.urlsafe_b64encode(
        hmac.new(b"secret", signing.encode(), hashlib.sha256).digest()
    ).rstrip(b"=").decode()
    with pytest.raises(ValueError):
        tokens.decode(f"{signing}.{signature}")


def test_connection_pool_rejects_acquire_after_close():
    async def scenario():
        pool = ConnectionPool("sqlite:///:memory:", size=2)
        async with pool.acquire() as connection:
            await connection.execute("CREATE TABLE items (id INTEGER)")
        await pool.close()
        with pytest.raises(RuntimeError, match="closed"):
            async with pool.acquire():
                pass

    asyncio.run(scenario())


def test_connection_pool_serializes_shared_memory_connections():
    async def scenario():
        pool = ConnectionPool("sqlite:///:memory:", size=2)
        entered = asyncio.Event()

        async def second_checkout():
            async with pool.acquire():
                entered.set()

        async with pool.acquire():
            task = asyncio.create_task(second_checkout())
            await asyncio.sleep(0)
            assert not entered.is_set()
        await asyncio.wait_for(task, timeout=1)
        assert entered.is_set()
        await pool.close()

    asyncio.run(scenario())


def test_connection_pool_close_wakes_pending_acquirer():
    async def scenario():
        pool = ConnectionPool("sqlite:///:memory:", size=2)
        errors = []

        async def pending_checkout():
            try:
                async with pool.acquire():
                    pass
            except RuntimeError as exc:
                errors.append(str(exc))

        async with pool.acquire():
            task = asyncio.create_task(pending_checkout())
            await asyncio.sleep(0)
            await asyncio.wait_for(pool.close(), timeout=1)
            await asyncio.wait_for(task, timeout=1)
        assert errors == ["Connection pool is closed"]

    asyncio.run(scenario())


def test_file_pool_allows_independent_connections(tmp_path):
    async def scenario():
        pool = ConnectionPool(f"sqlite:///{tmp_path / 'pool.db'}", size=2)
        async with pool.acquire() as first:
            async with pool.acquire() as second:
                assert first is not second
        await pool.close()

    asyncio.run(scenario())


def test_engine_release_preserves_memory_connection_and_returning_fetch_commits():
    async def scenario():
        engine = Engine("sqlite:///:memory:")
        connection = engine.connect()
        await connection.execute("CREATE TABLE items (name TEXT)")
        await engine.release(connection)
        assert not connection.closed
        row = await connection.fetchone(
            "INSERT INTO items(name) VALUES ('one') RETURNING name"
        )
        assert row["name"] == "one"
        assert (await connection.fetchone("SELECT COUNT(*) FROM items"))[0] == 1
        await engine.dispose()
        assert connection.closed

    asyncio.run(scenario())


def test_failed_migration_rolls_back_schema_and_rows(tmp_path):
    async def scenario():
        connection = Connection(":memory:")
        migration = Migration(
            "001_bad",
            "CREATE TABLE items (id INTEGER); "
            "INSERT INTO items VALUES (1); THIS IS NOT VALID SQL;",
        )
        with pytest.raises(sqlite3.OperationalError):
            await MigrationRunner(connection).apply(migration)
        row = await connection.fetchone(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'items'"
        )
        assert row is None
        await connection.close()

    asyncio.run(scenario())
