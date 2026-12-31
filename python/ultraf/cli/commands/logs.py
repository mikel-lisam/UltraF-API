"""Read application logs without loading an entire log into memory."""
from __future__ import annotations

from collections import deque
from pathlib import Path


def run(path: str = "logs/ultraf.log", lines: int = 100) -> None:
    if lines < 0:
        raise ValueError("lines must be non-negative")
    file = Path(path).expanduser()
    if not file.is_file():
        raise FileNotFoundError(f"Log file does not exist: {file}")
    if lines == 0:
        return
    with file.open("r", encoding="utf-8", errors="replace") as handle:
        tail = deque(handle, maxlen=lines)
    print("".join(tail), end="")


__all__ = ["run"]
