from __future__ import annotations

import asyncio
import socket
import sys

from ultraf import Application
from ultraf.background import Queue, Worker
from ultraf.cli.commands.database import _run_migrations
from ultraf.cli.commands.database import run as database_command
from ultraf.cli.diagnostics import load_app
from ultraf.cli.main import build_parser
from ultraf.database import Engine
from ultraf.database.migrations import MigrationRunner
from ultraf.interfaces.asgi import ASGIAdapter
from ultraf.observability.health import HealthRegistry
from ultraf.security import SSRFGuard
from ultraf.testing import TestClient


def test_health_fallback_runs_checks_without_leaking_errors():
    registry = HealthRegistry()
    registry.register("database", lambda: {"status": "ok"})
    app = Application()
    app.state.health_registry = registry
    client = TestClient(app)

    assert client.get("/health/live").json() == {"status": "alive"}
    assert client.get("/health/ready").status_code == 200

    def fail():
        raise RuntimeError("sensitive database password")

    registry.register("broken", fail)
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"
    assert "sensitive" not in response.text


def test_health_fallback_does_not_override_user_routes():
    app = Application()

    @app.get("/health/live")
    def live():
        return {"status": "custom"}

    assert TestClient(app).get("/health/live").json() == {"status": "custom"}


def test_asgi_adapter_preserves_headers_and_enforces_body_limit():
    async def scenario():
        app = Application(max_body_bytes=4)

        @app.post("/echo")
        async def echo(request):
            return {
                "body": (await request.body()).decode(),
                "headers": request.headers.get_list("x-test"),
            }

        async def call(body: bytes):
            messages = [
                {"type": "http.request", "body": body[:2], "more_body": True},
                {"type": "http.request", "body": body[2:]},
            ]
            sent = []

            async def receive():
                return messages.pop(0)

            async def send(message):
                sent.append(message)

            scope = {
                "type": "http",
                "method": "POST",
                "path": "/echo",
                "query_string": b"",
                "headers": [(b"x-test", b"one"), (b"x-test", b"two")],
                "client": ("127.0.0.1", 1234),
            }
            await ASGIAdapter(app)(scope, receive, send)
            return sent

        sent = await call(b"abcd")
        assert sent[0]["status"] == 201
        assert sent[1]["body"] == b'{"body": "abcd", "headers": ["one", "two"]}'
        sent = await call(b"abcde")
        assert sent[0]["status"] == 413

    asyncio.run(scenario())


def test_file_app_loading_and_database_cli(tmp_path, capsys):
    database = tmp_path / "cli.db"
    migrations = tmp_path / "migrations"
    migrations.mkdir()
    (migrations / "001_items.sql").write_text(
        "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT);"
        "INSERT INTO items(name) VALUES ('one');"
    )
    source = tmp_path / "main.py"
    source.write_text(
        "from dataclasses import dataclass\n"
        "from ultraf import Application\n"
        "@dataclass\n"
        "class Marker:\n"
        "    value: int = 1\n"
        f"app = Application(database_url='sqlite:///{database}')\n"
        "app.marker = Marker\n"
    )
    app = load_app(f"{source}:app")
    module = sys.modules[app.marker.__module__]
    assert module.Marker is app.marker

    database_command(f"{source}:app", "migrate", str(migrations))
    database_command(f"{source}:app", "status", str(migrations))
    output = capsys.readouterr().out
    assert "Database migrations applied" in output
    assert "Applied migrations: 001_items" in output
    assert "Pending migrations: none" in output

    args = build_parser().parse_args(
        ["database", "status", "main:app", "--directory", "migrations"]
    )
    assert args.database_command == "status"
    assert args.directory == "migrations"


def test_memory_engine_and_multi_statement_migrations(tmp_path):
    async def scenario():
        engine = Engine("sqlite:///:memory:")
        await engine.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        await engine.execute("INSERT INTO items(name) VALUES ('one')")
        connection = engine.connect()
        assert (await connection.fetchone("SELECT name FROM items"))["name"] == "one"

        migrations = tmp_path / "migrations"
        migrations.mkdir()
        (migrations / "002_more.sql").write_text(
            "CREATE TABLE audit (id INTEGER); INSERT INTO audit VALUES (1);"
        )
        await MigrationRunner(connection).apply_directory(migrations)
        assert (await connection.fetchone("SELECT COUNT(*) FROM audit"))[0] == 1
        await engine.dispose()

    asyncio.run(scenario())


def test_memory_migration_command_preserves_engine_schema(tmp_path):
    async def scenario():
        app = Application(database_url="sqlite:///:memory:")
        migrations = tmp_path / "migrations"
        migrations.mkdir()
        (migrations / "001_items.sql").write_text(
            "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT);"
            "INSERT INTO items(name) VALUES ('one');"
        )
        await _run_migrations(app, "migrate", migrations)
        await _run_migrations(app, "status", migrations)
        engine = app.state.get("database")
        connection = engine.connect()
        row = await connection.fetchone("SELECT name FROM items")
        assert row["name"] == "one"
        await engine.dispose()

    asyncio.run(scenario())


def test_worker_continues_after_failed_job():
    async def scenario():
        queue = Queue()
        processed = []

        async def handler(item):
            if item == 1:
                raise RuntimeError("bad job")
            processed.append(item)

        worker = Worker(queue, handler)
        task = asyncio.create_task(worker.run())
        await queue.put(1)
        await queue.put(2)
        await asyncio.wait_for(queue.join(), timeout=1)
        await worker.stop()
        await task
        assert processed == [2]

    asyncio.run(scenario())


def test_ssrf_guard_rejects_private_dns_answers():
    def private_resolver(*args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.8", 443))]

    guard = SSRFGuard(resolver=private_resolver)
    assert not guard.validate("https://example.com")
    assert SSRFGuard(allow_private=True, resolver=private_resolver).validate(
        "https://example.com"
    )
