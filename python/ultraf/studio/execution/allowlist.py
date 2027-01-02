"""Execution destination allowlist."""
from urllib.parse import urlsplit


class Allowlist:
    def __init__(self, allowed_hosts=None, allowed_origins=None) -> None:
        self.allowed_hosts = set(allowed_hosts or [])
        self.allowed_origins = set(allowed_origins or [])

    def allows(self, url: str) -> bool:
        parsed = urlsplit(url)
        # Relative references (no scheme, no host) stay in-process.
        if not parsed.hostname:
            return parsed.scheme in {"", "http", "https"}
        if parsed.scheme not in {"http", "https", ""}:
            return False
        if self.allowed_hosts and parsed.hostname not in self.allowed_hosts:
            return False
        if "*" in self.allowed_origins:
            return True
        scheme = parsed.scheme or "https"
        origin = f"{scheme}://{parsed.netloc}"
        return not self.allowed_origins or origin in self.allowed_origins

    def require(self, url: str) -> str:
        if not self.allows(url):
            from ..exceptions import StudioPermissionDenied

            raise StudioPermissionDenied("Request destination is not allowed")
        return url
