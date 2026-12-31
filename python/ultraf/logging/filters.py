import logging

from .redaction import RedactingFilter


class LevelFilter(logging.Filter):
    def __init__(self, level: str = "INFO") -> None:
        super().__init__()
        self.level = getattr(logging, level.upper(), logging.INFO)

    def filter(self, record: logging.LogRecord) -> bool:
        return record.levelno >= self.level

__all__ = ["LevelFilter", "RedactingFilter"]
