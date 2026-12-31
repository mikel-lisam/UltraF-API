"""Application logger factory."""
import logging

from .formatter import ConsoleFormatter, JsonFormatter


def get_logger(name: str = "ultraf", level: str = "INFO", json_format: bool = False) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter() if json_format else ConsoleFormatter())
        logger.addHandler(handler)
    return logger
