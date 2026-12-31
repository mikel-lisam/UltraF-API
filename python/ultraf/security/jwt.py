"""Small HMAC-SHA256 JSON Web Token implementation.

Applications with strict compliance requirements should use a vetted JWT
library; this module is intended for self-contained development and tests.
"""
import base64
import hashlib
import hmac
import json
import time

def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode()

def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))

class JWT:
    def __init__(self, secret: str, algorithm: str = "HS256") -> None:
        if algorithm != "HS256":
            raise ValueError("This self-contained implementation supports HS256")
        self.secret = secret.encode()
        self.algorithm = algorithm

    def encode(self, claims: dict, expires_in: int | None = None) -> str:
        claims = dict(claims)
        if expires_in is not None:
            claims["exp"] = int(time.time()) + expires_in
        header = _b64encode(json.dumps({"alg": self.algorithm, "typ": "JWT"}, separators=(",", ":")).encode())
        payload = _b64encode(json.dumps(claims, separators=(",", ":")).encode())
        signing = f"{header}.{payload}"
        signature = _b64encode(hmac.new(self.secret, signing.encode(), hashlib.sha256).digest())
        return f"{signing}.{signature}"

    def decode(self, token: str, verify_exp: bool = True) -> dict:
        try:
            header, payload, signature = token.split(".")
            expected = _b64encode(hmac.new(self.secret, f"{header}.{payload}".encode(), hashlib.sha256).digest())
            if not hmac.compare_digest(signature, expected):
                raise ValueError("Invalid token signature")
            claims = json.loads(_b64decode(payload))
            if verify_exp and "exp" in claims and claims["exp"] < time.time():
                raise ValueError("Token has expired")
            return claims
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            raise ValueError("Invalid token") from exc

def create_token(secret: str, claims: dict, expires_in: int | None = None) -> str:
    return JWT(secret).encode(claims, expires_in)

def decode_token(secret: str, token: str) -> dict:
    return JWT(secret).decode(token)
