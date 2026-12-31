"""In-memory ring buffer of recent log records for the Studio logs view."""
from __future__ import annotations

import logging
from collections import deque
from datetime import UTC, datetime


class LogBuffer(logging.Handler):
    """Capture the most recent records for the Studio ``/studio/logs`` route."""

    def __init__(self, capacity: int = 200) -> None:
        super().__init__()
        self.records: deque[dict] = deque(maxlen=capacity)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.records.append(
                {
                    "timestamp": datetime.fromtimestamp(record.created, UTC).isoformat(),
                    "level": record.levelname,
                    "message": record.getMessage(),
                }
            )
        except Exception:  # pragma: no cover - never break logging
            self.handleError(record)

    def list(self) -> list[dict]:
        return list(self.records)


__all__ = ["LogBuffer"]
