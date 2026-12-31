"""Small, thread-safe-friendly application state container."""
from collections.abc import Iterator
from typing import Any


class State:
    def __init__(self, **values: Any) -> None:
        self._values = dict(values)

    def __getattr__(self, name: str) -> object:
        try:
            return self._values[name]
        except KeyError as exc:
            raise AttributeError(name) from exc

    def __setattr__(self, name: str, value: object) -> None:
        if name.startswith("_"):
            object.__setattr__(self, name, value)
        else:
            self._values[name] = value

    def __getitem__(self, key: str) -> Any:
        return self._values[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self._values[key] = value

    def __contains__(self, key: str) -> bool:
        return key in self._values

    def get(self, key: str, default: Any = None) -> Any:
        return self._values.get(key, default)

    def setdefault(self, key: str, default: Any = None) -> Any:
        return self._values.setdefault(key, default)

    def update(self, values: dict[str, Any] | None = None, **kwargs: Any) -> None:
        self._values.update(values or {})
        self._values.update(kwargs)

    def items(self):
        return self._values.items()

    def keys(self):
        return self._values.keys()

    def __iter__(self) -> Iterator[str]:
        return iter(self._values)
