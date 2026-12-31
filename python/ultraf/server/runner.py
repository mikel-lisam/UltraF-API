"""ASGI server entry points used by the CLI and embedding applications.

Uvicorn provides the production HTTP/1.1 and HTTP/2 server, lifecycle
management, graceful shutdown, and worker/reload support.  Keeping the server
behind this small interface lets applications use any ASGI callable.
"""
from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path
from typing import Any


def _import_location(location: str) -> str:
    """Convert ``file.py:app`` to an import string for Uvicorn child processes."""
    if ":" not in location:
        raise ValueError("Application location must be in the form module:app or file.py:app")
    path, attribute = location.rsplit(":", 1)
    if not path.endswith(".py"):
        cwd = str(Path.cwd())
        if cwd not in sys.path:
            sys.path.insert(0, cwd)
        existing = os.getenv("PYTHONPATH")
        os.environ["PYTHONPATH"] = cwd + (os.pathsep + existing if existing else "")
        return location
    file = Path(path).expanduser().resolve()
    if not file.is_file():
        raise FileNotFoundError(f"Application file does not exist: {file}")
    if not attribute:
        raise ValueError("Application location must include an attribute")
    parent = str(file.parent)
    if parent not in sys.path:
        sys.path.insert(0, parent)
    existing = os.getenv("PYTHONPATH")
    os.environ["PYTHONPATH"] = parent + (os.pathsep + existing if existing else "")
    return f"{file.stem}:{attribute}"


def _uvicorn():
    try:
        import uvicorn
    except ImportError as exc:  # pragma: no cover - normal installs include it
        raise RuntimeError(
            "The UltraF server requires Uvicorn. Install ultraf-api with its "
            "server dependencies before running 'ultraf run'."
        ) from exc
    return uvicorn


async def run(
    app: Any,
    host: str = "127.0.0.1",
    port: int = 8000,
    *,
    log_level: str = "info",
) -> None:
    """Serve an ASGI application until the server is stopped."""
    uvicorn = _uvicorn()
    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        log_level=log_level.lower(),
        lifespan="on",
    )
    server = uvicorn.Server(config)
    await server.serve()


def run_sync(
    app: Any,
    host: str = "127.0.0.1",
    port: int = 8000,
    *,
    workers: int = 1,
    reload: bool = False,
    location: str | None = None,
    log_level: str = "info",
) -> None:
    """Run an ASGI app synchronously.

    ``workers`` and ``reload`` require an import string because Uvicorn must
    spawn or reload processes.  The CLI supplies ``location`` automatically;
    embedders can pass it when using those options directly.
    """
    if workers < 1:
        raise ValueError("workers must be at least 1")
    if workers > 1 or reload:
        if not location:
            raise ValueError("workers and reload require an application import location")
        _uvicorn().run(
            _import_location(location),
            host=host,
            port=port,
            workers=workers,
            reload=reload,
            log_level=log_level.lower(),
        )
        return
    if app is None:
        if not location:
            raise ValueError("An ASGI application or import location is required")
        _uvicorn().run(
            _import_location(location),
            host=host,
            port=port,
            log_level=log_level.lower(),
        )
        return
    asyncio.run(run(app, host=host, port=port, log_level=log_level))


__all__ = ["run", "run_sync"]
