"""API key generation and verification."""
import hashlib
import secrets
from dataclasses import dataclass


@dataclass
class APIKey:
    key_id: str
    name: str
    scopes: set[str]
    key_hash: str

def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()

class APIKeyManager:
    def __init__(self) -> None:
        self._keys: dict[str, APIKey] = {}

    def create(self, name: str, scopes=None, key_id: str | None = None) -> tuple[APIKey, str]:
        raw = secrets.token_urlsafe(32)
        key = APIKey(key_id or secrets.token_hex(8), name, set(scopes or []), _digest(raw))
        self._keys[key.key_id] = key
        return key, raw

    def verify(self, raw: str, key_id: str | None = None) -> APIKey | None:
        digest = _digest(raw)
        for key in self._keys.values():
            if (key_id is None or key.key_id == key_id) and secrets.compare_digest(key.key_hash, digest):
                return key
        return None

    def revoke(self, key_id: str) -> None:
        self._keys.pop(key_id, None)
