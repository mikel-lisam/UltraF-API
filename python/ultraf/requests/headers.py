"""Case-insensitive HTTP headers."""
from collections.abc import Mapping

class Headers(Mapping):
    def __init__(self, headers=None) -> None:
        self._headers = {}
        if hasattr(headers, "items"):
            headers = headers.items()
        for key, value in headers or []:
            self._headers[str(key).lower()] = str(value)

    def __getitem__(self, key: str) -> str:
        return self._headers[key.lower()]

    def __iter__(self):
        return iter(self._headers)

    def __len__(self) -> int:
        return len(self._headers)

    def get(self, key: str, default=None):
        return self._headers.get(key.lower(), default)

    def items(self):
        return self._headers.items()

    def get_list(self, key: str) -> list[str]:
        value = self.get(key)
        return value.split(",") if value else []
