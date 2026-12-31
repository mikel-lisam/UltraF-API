"""Dataset expansion for parameterized tests."""
import csv
import json
from pathlib import Path


class Dataset:
    def __init__(self, rows: list[dict]) -> None:
        self.rows = rows

    def __iter__(self):
        return iter(self.rows)

    @classmethod
    def from_json(cls, path: str | Path) -> "Dataset":
        value = json.loads(Path(path).read_text())
        return cls(value if isinstance(value, list) else [value])

    @classmethod
    def from_csv(cls, path: str | Path) -> "Dataset":
        with Path(path).open(newline="") as handle:
            return cls(list(csv.DictReader(handle)))
