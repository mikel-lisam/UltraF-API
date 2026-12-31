"""OpenID Connect configuration and ID token claims."""
from dataclasses import dataclass

from .jwt import JWT


@dataclass
class OIDCSettings:
    issuer: str
    client_id: str
    client_secret: str
    jwks_url: str

class OIDC:
    def __init__(self, settings: OIDCSettings, signing_secret: str) -> None:
        self.settings = settings
        self.tokens = JWT(signing_secret)

    def create_id_token(self, subject: str, **claims) -> str:
        return self.tokens.encode({"iss": self.settings.issuer, "aud": self.settings.client_id, "sub": subject, **claims}, expires_in=3600)
