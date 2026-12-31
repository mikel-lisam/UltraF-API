"""Logging diagnostics helpers."""
import logging


def diagnostics() -> dict:
    return {"handlers": sum(len(logger.handlers) for logger in logging.root.manager.loggerDict.values() if hasattr(logger, "handlers"))}
