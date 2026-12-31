"""Studio authentication helpers."""
import secrets
from dataclasses import dataclass

from ultraf.security import JWT, User


@dataclass
class StudioCredentials:
    username: str
    password: str

class StudioAuthenticator:
    def __init__(self, users: dict[str, str] | None = None, signing_secret: str | None = None) -> None:
        self.users = users or {}
        # A per-instance random secret avoids a shared, publicly known default.
        self.tokens = JWT(signing_secret or secrets.token_urlsafe(32))

    def authenticate(self, username: str, password: str) -> User | None:
        import hmac
        expected = self.users.get(username, "")
        if expected and hmac.compare_digest(expected, password):
            return User(username, username)
        return None

    def issue_token(self, user: User) -> str:
        return self.tokens.encode({"sub": user.id, "roles": sorted(user.roles or [])}, expires_in=3600)

    def verify_token(self, token: str) -> dict | None:
        try:
            return self.tokens.decode(token)
        except ValueError:
            return None
