"""Trusted Host header validation."""
from __future__ import annotations

from urllib.parse import urlsplit


def _hostname(value: str) -> str | None:
    """Return a normalized hostname, or None for a malformed Host value."""
    if not isinstance(value, str) or not value or any(char.isspace() for char in value):
        return None
    if any(char in value for char in "/\\@?#"):
        return None
    try:
        parsed = urlsplit("//" + value)
        # Accessing port validates malformed and out-of-range ports.
        _ = parsed.port
        if parsed.username is not None or parsed.password is not None:
            return None
        if parsed.path or parsed.query or parsed.fragment:
            return None
        hostname = parsed.hostname
    except (TypeError, ValueError):
        return None
    if not hostname:
        return None
    return hostname.lower().rstrip(".")


class TrustedHosts:
    def __init__(self, hosts=None, allow_any: bool = False) -> None:
        if isinstance(hosts, str):
            hosts = [hosts]
        normalized = {_hostname(host) for host in (hosts or [])}
        self.hosts = {host for host in normalized if host is not None}
        self.allow_any = allow_any

    def allows(self, host: str) -> bool:
        hostname = _hostname(host)
        if hostname is None:
            return False
        if self.allow_any:
            return True
        if not self.hosts:
            return False
        return hostname in self.hosts

    def validate(self, host: str) -> bool:
        if not self.allows(host):
            from ultraf.exceptions import HTTPException

            raise HTTPException(400, "Invalid host header")
        return True


__all__ = ["TrustedHosts"]
