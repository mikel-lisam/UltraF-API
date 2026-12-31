"""URL validation for outbound request protections."""
import ipaddress
from urllib.parse import urlsplit

class SSRFGuard:
    def __init__(self, allow_private: bool = False, allowed_hosts=None) -> None:
        self.allow_private = allow_private
        self.allowed_hosts = set(allowed_hosts or [])

    def validate(self, url: str) -> bool:
        parsed = urlsplit(url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return False
        if self.allowed_hosts and parsed.hostname not in self.allowed_hosts:
            return False
        if not self.allow_private:
            try:
                address = ipaddress.ip_address(parsed.hostname)
                if address.is_private or address.is_loopback or address.is_link_local or address.is_reserved:
                    return False
            except ValueError:
                # Hostnames are resolved by the HTTP client; callers should
                # additionally resolve and validate addresses at connection time.
                pass
        return True

    def require(self, url: str) -> str:
        if not self.validate(url):
            from ultraf.exceptions import HTTPException
            raise HTTPException(400, "Unsafe URL")
        return url
