"""Bridge for native logging events."""
from .logger import get_logger


def write_event(event: dict, logger=None) -> None:
    logger = logger or get_logger("ultraf.native")
    logger.info(event.get("message", "native event"), extra=event)
