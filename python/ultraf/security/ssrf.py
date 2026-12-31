"""URL validation for outbound request protections."""
from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit


class SSRFGuard:
    def __init__(self, allow_private: bool = False, allowed_hosts=None, resolver=None) -> None:
        self.allow_private = allow_private
        if isinstance(allowed_hosts, str):
            allowed_hosts = [allowed_hosts]
        self.allowed_hosts = {
            str(host).lower().rstrip(".") for host in (allowed_hosts or [])
        }
        self._resolver = resolver

    @staticmethod
    def _hostname_allowed(hostname: str, allowed_hosts: set[str]) -> bool:
        if not allowed_hosts or hostname in allowed_hosts:
            return True
        return any(
            pattern.startswith("*.")
            and hostname.endswith(pattern[1:])
            and hostname != pattern[2:]
            for pattern in allowed_hosts
        )

    @staticmethod
    def _is_unsafe(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
        # is_global excludes loopback, link-local, private, reserved, multicast,
        # unspecified, and special-purpose ranges on supported Python versions.
        return not address.is_global

    def _resolve(self, hostname: str, port: int) -> list[ipaddress.IPv4Address | ipaddress.IPv6Address]:
        try:
            return [ipaddress.ip_address(hostname)]
        except ValueError:
            pass
        resolver = self._resolver or socket.getaddrinfo
        try:
            records = resolver(hostname, port, type=socket.SOCK_STREAM)
        except (OSError, ValueError, socket.gaierror):
            return []
        addresses = []
        for record in records:
            try:
                raw_address = record[4][0]
                if not isinstance(raw_address, str):
                    continue
                addresses.append(ipaddress.ip_address(raw_address.split("%", 1)[0]))
            except (IndexError, TypeError, ValueError):
                continue
        return addresses

    def validate(self, url: str) -> bool:
        if not isinstance(url, str):
            return False
        try:
            parsed = urlsplit(url)
            # Accessing port also validates malformed/out-of-range values.
            port = parsed.port or (443 if parsed.scheme == "https" else 80)
        except (TypeError, ValueError):
            return False
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            return False
        if parsed.username is not None or parsed.password is not None:
            return False
        hostname = parsed.hostname.lower().rstrip(".")
        if not self._hostname_allowed(hostname, self.allowed_hosts):
            return False
        if self.allow_private:
            return True
        addresses = self._resolve(hostname, port)
        # Resolution failure is denied by default.  If any answer is unsafe,
        # reject the URL rather than allowing a client to choose that answer.
        return bool(addresses) and all(not self._is_unsafe(address) for address in addresses)

    def require(self, url: str) -> str:
        if not self.validate(url):
            from ultraf.exceptions import HTTPException

            raise HTTPException(400, "Unsafe URL")
        return url


__all__ = ["SSRFGuard"]
