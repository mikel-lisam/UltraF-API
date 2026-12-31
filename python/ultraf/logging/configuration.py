"""Configure logging from a mapping or TOML-like dictionary."""
import logging

from .logger import get_logger


def configure_logging(config: dict | None = None, **kwargs) -> logging.Logger:
    config = config or {}
    logging_config = config.get("logging", config)
    return get_logger(level=logging_config.get("level", kwargs.get("level", "INFO")),
                      json_format=logging_config.get("format") == "json")
