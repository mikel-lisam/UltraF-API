"""CLI diagnostics and application loading helpers."""
from __future__ import annotations

import hashlib
import importlib
import importlib.util
import sys
from pathlib import Path


def load_app(location: str):
    """Load an application from ``path/to/file.py:app`` or ``module:app``.

    File modules are inserted into ``sys.modules`` before execution.  This is
    important for dataclasses, pickle, and modules that import themselves or
    sibling modules while being loaded.
    """
    if ":" not in location:
        raise ValueError("Application location must be in the form path.py:app or module:app")
    path, attribute = location.rsplit(":", 1)
    if not path or not attribute:
        raise ValueError("Application location must include both a module and an attribute")
    if path.endswith(".py"):
        file = Path(path).expanduser().resolve()
        if not file.is_file():
            raise FileNotFoundError(f"Application file does not exist: {file}")
        # A stable, valid module name avoids collisions when two files have the
        # same basename and also makes dataclass module lookup reliable.
        digest = hashlib.sha256(str(file).encode()).hexdigest()[:12]
        module_name = f"_ultraf_app_{file.stem}_{digest}"
        spec = importlib.util.spec_from_file_location(module_name, file)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load application from {file}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        parent = str(file.parent)
        if parent not in sys.path:
            sys.path.insert(0, parent)
        try:
            spec.loader.exec_module(module)
        except Exception:
            sys.modules.pop(module_name, None)
            raise
    else:
        # Console entry points put the script directory, not the caller's
        # working directory, on sys.path.  Project modules such as main:app
        # must nevertheless load from the directory where the CLI was invoked.
        cwd = str(Path.cwd())
        if cwd not in sys.path:
            sys.path.insert(0, cwd)
        module = importlib.import_module(path)
    try:
        return getattr(module, attribute)
    except AttributeError as exc:
        raise AttributeError(f"Application attribute {attribute!r} was not found in {path}") from exc


def doctor() -> dict:
    """Return installation details without requiring optional native code."""
    try:
        native = importlib.util.find_spec("ultraf._native") is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        native = False
    try:
        server = importlib.util.find_spec("uvicorn") is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        server = False
    return {
        "python": sys.version.split()[0],
        "native": native,
        "server": server,
    }


__all__ = ["doctor", "load_app"]
