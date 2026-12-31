"""CSRF token generation and validation."""
import hashlib
import hmac
import secrets


class CSRFManager:
    def __init__(self, secret: str) -> None:
        self.secret = secret.encode()

    def generate(self, session_id: str) -> str:
        nonce = secrets.token_urlsafe(16)
        signature = hmac.new(self.secret, f"{session_id}:{nonce}".encode(), hashlib.sha256).hexdigest()
        return f"{nonce}.{signature}"

    def validate(self, session_id: str, token: str) -> bool:
        try:
            nonce, signature = token.split(".", 1)
            expected = hmac.new(self.secret, f"{session_id}:{nonce}".encode(), hashlib.sha256).hexdigest()
            return hmac.compare_digest(signature, expected)
        except (ValueError, AttributeError):
            return False
