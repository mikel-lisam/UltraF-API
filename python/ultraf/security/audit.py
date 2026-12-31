"""In-memory audit event log."""
from dataclasses import dataclass, field
from datetime import datetime, timezone

@dataclass
class AuditEvent:
    action: str
    actor: str | None = None
    resource: str | None = None
    metadata: dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class AuditLog:
    def __init__(self, max_events: int = 1000) -> None:
        self.max_events = max_events
        self.events: list[AuditEvent] = []

    def record(self, action: str, actor: str | None = None, resource: str | None = None, **metadata) -> AuditEvent:
        event = AuditEvent(action, actor, resource, metadata)
        self.events.append(event)
        del self.events[:-self.max_events]
        return event

    def for_actor(self, actor: str) -> list[AuditEvent]:
        return [event for event in self.events if event.actor == actor]
