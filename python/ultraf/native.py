"""Optional native boundary.

Source checkouts use the Python implementation when the extension has not been
built.  A Maturin wheel installs ``ultraf._native`` and this module delegates to
it without changing the public application API.

These primitives form a standalone, contract-tested boundary: the routing
engine compiles its own Python regular expressions, while these functions are
available to embeddings and integrations that need the native path handling.
"""
from __future__ import annotations

import re
from typing import Any, cast

from ._version import __version__ as _package_version

_implementation: Any = None
try:
    from . import _native

    _implementation = _native
except ImportError:
    pass


native_available = _implementation is not None


def available() -> bool:
    return bool(_implementation.available()) if _implementation is not None else False


def version() -> str:
    if _implementation is not None:
        return cast(str, _implementation.version())
    return _package_version


def request_handle(request: dict) -> dict:
    if _implementation is not None:
        return cast(dict, _implementation.request_handle(request))
    result = dict(request)
    if "path" in result:
        result["path"] = normalize_path(str(result["path"]))
    return result


def normalize_path(path: str) -> str:
    if _implementation is not None:
        return cast(str, _implementation.normalize_path(path))
    return "/" + "/".join(part for part in path.split("/") if part)


def _python_match(pattern: str, path: str) -> dict[str, str] | None:
    pattern_parts = [part for part in pattern.split("/") if part]
    path_parts = [part for part in path.split("/") if part]
    if len(pattern_parts) != len(path_parts):
        return None
    values: dict[str, str] = {}
    for expected, actual in zip(pattern_parts, path_parts, strict=True):
        if expected.startswith("{") and expected.endswith("}"):
            parameter = expected[1:-1]
            name, _, converter = parameter.partition(":")
            if not name:
                raise ValueError("route parameter name cannot be empty")
            if converter == "int" and not re.fullmatch(r"-?[0-9]+", actual):
                return None
            if converter == "float" and not re.fullmatch(
                r"-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", actual
            ):
                return None
            values[name] = actual
        elif expected != actual:
            return None
    return values


def match_route(pattern: str, path: str) -> dict[str, str] | None:
    if _implementation is not None:
        return cast("dict[str, str] | None", _implementation.match_route(pattern, path))
    return _python_match(pattern, path)


def runtime_info() -> dict[str, Any]:
    if _implementation is not None:
        return cast("dict[str, Any]", _implementation.runtime_info())
    return {"implementation": "python", "version": _package_version}


__all__ = [
    "native_available",
    "available",
    "version",
    "request_handle",
    "normalize_path",
    "match_route",
    "runtime_info",
]
