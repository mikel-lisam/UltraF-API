"""Lightweight tracing span context."""
import uuid
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass
class Span:
    name: str
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    span_id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    start: datetime = field(default_factory=lambda: datetime.now(UTC))
    attributes: dict = field(default_factory=dict)

@contextmanager
def trace(name: str, **attributes):
    span = Span(name, attributes=attributes)
    try:
        yield span
    finally:
        span.attributes["completed"] = True
