"""Dependency-free JSON serialization helpers used by responses and models."""
from __future__ import annotations

import base64
import json
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from enum import Enum
from typing import Any
from uuid import UUID

_SECRET_MASK = "***********"


def _secret_str_type():
    """Return the SecretStr class, or None when the security module is absent.

    Imported lazily so this dependency-free serialization module never creates
    an import cycle with the security package.
    """
    try:
        from ultraf.security.secrets import SecretStr

        return SecretStr
    except Exception:  # pragma: no cover - security module always available
        return None


def to_jsonable(value: Any) -> Any:
    """Convert common Python values into JSON-compatible values.

    Model instances are handled through their public ``model_dump`` interface,
    which keeps this module independent of the model implementation.
    ``SecretStr`` values are replaced with a fixed mask so secrets never reach
    a JSON response, a log line, or a serialized payload.
    """
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    secret_type = _secret_str_type()
    if secret_type is not None and isinstance(value, secret_type):
        return _SECRET_MASK
    if isinstance(value, Enum):
        return to_jsonable(value.value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, bytes):
        return base64.b64encode(value).decode("ascii")
    if hasattr(value, "model_dump") and callable(value.model_dump):
        return to_jsonable(value.model_dump())
    if is_dataclass(value) and not isinstance(value, type):
        return to_jsonable(asdict(value))
    if isinstance(value, dict):
        return {str(key): to_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [to_jsonable(item) for item in value]
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def json_dumps(value: Any, **kwargs: Any) -> str:
    """Serialize *value* with UltraF's common JSON conversion rules."""
    kwargs.setdefault("allow_nan", False)
    return json.dumps(to_jsonable(value), **kwargs)


def json_loads(value: str | bytes) -> Any:
    """Decode a JSON document."""
    return json.loads(value)


__all__ = ["json_dumps", "json_loads", "to_jsonable"]
