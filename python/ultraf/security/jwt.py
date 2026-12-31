"""Small HMAC-SHA256 JSON Web Token implementation.

Applications with strict compliance requirements should use a vetted JWT
library; this module is intended for self-contained development and tests.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import math
import time
from typing import Any


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64decode(value: str) -> bytes:
    if not isinstance(value, str):
        raise ValueError("invalid base64 value")
    padded = value + "=" * (-len(value) % 4)
    return base64.b64decode(padded, altchars=b"-_", validate=True)


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"Invalid JSON numeric constant: {value}")


def _json_object(value: bytes) -> dict[str, Any]:
    decoded = json.loads(
        value.decode("utf-8"), parse_constant=_reject_json_constant
    )
    if not isinstance(decoded, dict):
        raise ValueError("JWT payload must be an object")
    return decoded


def _finite_time_claim(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    return isinstance(value, float) and math.isfinite(value)


class JWT:
    def __init__(self, secret: str, algorithm: str = "HS256") -> None:
        if not isinstance(secret, str) or not secret:
            raise ValueError("A non-empty JWT secret is required")
        if algorithm != "HS256":
            raise ValueError("This self-contained implementation supports HS256")
        self.secret = secret.encode("utf-8")
        self.algorithm = algorithm

    def encode(self, claims: dict, expires_in: int | None = None) -> str:
        if not isinstance(claims, dict):
            raise TypeError("JWT claims must be a dictionary")
        claims = dict(claims)
        if expires_in is not None:
            if isinstance(expires_in, bool) or not isinstance(expires_in, (int, float)):
                raise TypeError("expires_in must be numeric")
            claims["exp"] = int(time.time()) + int(expires_in)
        header = _b64encode(
            json.dumps(
                {"alg": self.algorithm, "typ": "JWT"}, separators=(",", ":")
            ).encode("utf-8")
        )
        payload = _b64encode(
            json.dumps(claims, separators=(",", ":"), allow_nan=False).encode("utf-8")
        )
        signing = f"{header}.{payload}"
        signature = _b64encode(hmac.new(self.secret, signing.encode("ascii"), hashlib.sha256).digest())
        return f"{signing}.{signature}"

    def decode(self, token: str, verify_exp: bool = True) -> dict:
        try:
            if not isinstance(token, str):
                raise ValueError("token must be a string")
            header_part, payload_part, signature = token.split(".")
            header = _json_object(_b64decode(header_part))
            if header.get("alg") != self.algorithm:
                raise ValueError("Unexpected token algorithm")
            expected = _b64encode(
                hmac.new(
                    self.secret,
                    f"{header_part}.{payload_part}".encode("ascii"),
                    hashlib.sha256,
                ).digest()
            )
            if not hmac.compare_digest(signature, expected):
                raise ValueError("Invalid token signature")
            claims = _json_object(_b64decode(payload_part))
            now = time.time()
            if verify_exp and "exp" in claims:
                expires = claims["exp"]
                if not _finite_time_claim(expires):
                    raise ValueError("Invalid expiration claim")
                if expires <= now:
                    raise ValueError("Token has expired")
            if "nbf" in claims:
                not_before = claims["nbf"]
                if not _finite_time_claim(not_before):
                    raise ValueError("Invalid not-before claim")
                if not_before > now:
                    raise ValueError("Token is not active yet")
            return claims
        except (ValueError, TypeError, json.JSONDecodeError, binascii.Error, UnicodeError) as exc:
            raise ValueError("Invalid token") from exc


def create_token(secret: str, claims: dict, expires_in: int | None = None) -> str:
    return JWT(secret).encode(claims, expires_in)


def decode_token(secret: str, token: str) -> dict:
    return JWT(secret).decode(token)


__all__ = ["JWT", "create_token", "decode_token"]
