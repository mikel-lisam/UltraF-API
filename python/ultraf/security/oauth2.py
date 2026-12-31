"""OAuth2 configuration value objects."""
from dataclasses import dataclass, field


@dataclass
class OAuth2Settings:
    client_id: str
    client_secret: str
    authorization_url: str
    token_url: str
    scopes: list[str] = field(default_factory=list)
    redirect_uri: str | None = None

    def authorization_url_with_state(self, state: str) -> str:
        from urllib.parse import urlencode
        separator = "&" if "?" in self.authorization_url else "?"
        return self.authorization_url + separator + urlencode({"client_id": self.client_id, "redirect_uri": self.redirect_uri or "", "response_type": "code", "scope": " ".join(self.scopes), "state": state})
