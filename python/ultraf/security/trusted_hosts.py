"""Trusted host validation."""
from urllib.parse import urlsplit

class TrustedHosts:
    def __init__(self, hosts=None, allow_any: bool = False) -> None:
        self.hosts = set(hosts or [])
        self.allow_any = allow_any

    def allows(self, host: str) -> bool:
        hostname = urlsplit("//" + host).hostname or host
        return self.allow_any or not self.hosts or hostname in self.hosts

    def validate(self, host: str) -> bool:
        if not self.allows(host):
            from ultraf.exceptions import HTTPException
            raise HTTPException(400, "Invalid host header")
        return True
