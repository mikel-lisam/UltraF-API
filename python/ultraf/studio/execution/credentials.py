"""Credential redaction and forwarding policy."""
from dataclasses import dataclass


@dataclass
class CredentialPolicy:
    allow_authorization: bool = False
    allow_cookies: bool = False

    def filter_headers(self, headers: dict) -> dict:
        return {key: value for key, value in headers.items()
                if (self.allow_authorization or key.lower() != "authorization")
                and (self.allow_cookies or key.lower() != "cookie")}
