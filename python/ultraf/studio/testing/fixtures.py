"""Fixture data helpers."""
import json
from pathlib import Path


class Fixtures:
    def __init__(self, values: dict | None = None) -> None:
        self.values = values or {}

    def get(self, name: str, default=None):
        return self.values.get(name, default)

    @classmethod
    def from_file(cls, path: str | Path) -> "Fixtures":
        return cls(json.loads(Path(path).read_text()))
