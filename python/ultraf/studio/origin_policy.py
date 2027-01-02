"""Studio origin allowlist."""
from urllib.parse import urlsplit


class OriginPolicy:
    """Exact origins plus optional wildcard-suffix patterns.

    Patterns look like ``*.example.com`` (any scheme) or
    ``https://*.example.com`` (scheme-locked).  ``*`` allows any origin.
    """

    def __init__(self, allowed_origins=None, allowed_origin_patterns=None) -> None:
        self.allowed_origins = set(allowed_origins or [])
        self.allowed_origin_patterns = list(allowed_origin_patterns or [])

    def _matches_pattern(self, origin: str) -> bool:
        parsed = urlsplit(origin)
        hostname = (parsed.hostname or "").lower()
        if not hostname:
            return False
        for pattern in self.allowed_origin_patterns:
            pat = pattern.strip().lower()
            scheme = None
            host_pat = pat
            if "://" in pat:
                scheme, _, host_pat = pat.partition("://")
            host_pat = host_pat.strip("/").split("/")[0]
            if scheme is not None and parsed.scheme.lower() != scheme:
                continue
            if host_pat.startswith("*."):
                suffix = host_pat[1:]  # ".example.com"
                if hostname.endswith(suffix) and hostname != suffix[1:]:
                    return True
            elif hostname == host_pat:
                return True
        return False

    def allows(self, origin: str | None) -> bool:
        if not origin:
            return True
        if "*" in self.allowed_origins:
            return True
        return origin in self.allowed_origins or self._matches_pattern(origin)

    def validate(self, origin: str | None) -> None:
        from .exceptions import StudioPermissionDenied

        if not self.allows(origin):
            raise StudioPermissionDenied("Origin is not allowed")
