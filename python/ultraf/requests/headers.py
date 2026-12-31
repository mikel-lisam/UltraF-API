"""Case-insensitive, multi-value HTTP headers."""
from __future__ import annotations

from typing import cast


class Headers(dict):
    """A dict-compatible mapping with normalized names and repeated values."""

    def __init__(self, headers=None) -> None:
        self._lists: dict[str, list[str]] = {}
        super().__init__()
        if isinstance(headers, Headers):
            items = headers.raw_items()
        elif hasattr(headers, "items"):
            items = headers.items()
        else:
            items = headers or []
        for key, value in items:
            values = value if isinstance(value, (list, tuple)) else [value]
            normalized = str(key).lower()
            self._lists.setdefault(normalized, []).extend(str(item) for item in values)
            super().__setitem__(normalized, self._lists[normalized][-1])

    def __getitem__(self, key: str) -> str:
        return cast(str, super().__getitem__(str(key).lower()))

    def __setitem__(self, key: str, value: str) -> None:
        normalized = str(key).lower()
        values = value if isinstance(value, (list, tuple)) else [value]
        self._lists[normalized] = [str(item) for item in values]
        super().__setitem__(normalized, self._lists[normalized][-1])

    def __delitem__(self, key: str) -> None:
        normalized = str(key).lower()
        self._lists.pop(normalized, None)
        super().__delitem__(normalized)

    def get(self, key: str, default=None):
        return super().get(str(key).lower(), default)

    def setdefault(self, key: str, default=None):
        normalized = str(key).lower()
        if normalized in self:
            return self[normalized]
        self[normalized] = default
        return default

    def pop(self, key: str, *default):
        normalized = str(key).lower()
        self._lists.pop(normalized, None)
        return super().pop(normalized, *default)

    def update(self, *args, **kwargs) -> None:
        if len(args) > 1:
            raise TypeError(f"update expected at most 1 argument, got {len(args)}")
        if args:
            other = args[0]
            if isinstance(other, Headers):
                items = other.raw_items()
            elif hasattr(other, "items"):
                items = other.items()
            else:
                items = other
            for key, value in items:
                self[key] = value
        for key, value in kwargs.items():
            self[key] = value

    def raw_items(self):
        for key, values in self._lists.items():
            for value in values:
                yield key, value

    def get_list(self, key: str) -> list[str]:
        return list(self._lists.get(str(key).lower(), []))


__all__ = ["Headers"]
