"""Logging handler factories."""
import logging
import logging.handlers
import sys
from pathlib import Path


def console_handler(level: str = "INFO") -> logging.Handler:
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    return handler

def file_handler(path: str | Path, level: str = "INFO") -> logging.Handler:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(path, maxBytes=10 * 1024 * 1024, backupCount=5)
    handler.setLevel(level)
    return handler
