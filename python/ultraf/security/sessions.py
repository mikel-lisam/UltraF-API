"""In-memory session store with expiring sessions."""
import secrets
import time
from dataclasses import dataclass, field


@dataclass
class Session:
    id: str
    data: dict
    expires_at: float
    created_at: float = field(default_factory=time.time)

class SessionStore:
    def __init__(self, ttl_seconds: int = 3600) -> None:
        self.ttl_seconds = ttl_seconds
        self._sessions: dict[str, Session] = {}

    def create(self, data: dict | None = None) -> Session:
        session = Session(secrets.token_urlsafe(32), dict(data or {}), time.time() + self.ttl_seconds)
        self._sessions[session.id] = session
        return session

    def get(self, session_id: str) -> Session | None:
        session = self._sessions.get(session_id)
        if not session or session.expires_at < time.time():
            self._sessions.pop(session_id, None)
            return None
        return session

    def delete(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    def clear(self) -> None:
        self._sessions.clear()
