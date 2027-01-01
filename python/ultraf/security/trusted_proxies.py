"""Trusted reverse-proxy validation for forwarded headers.

When an UltraF application runs behind a reverse proxy (nginx, a load
balancer, a cloud platform), the proxy appends ``X-Forwarded-Proto`` and
``X-Forwarded-For`` headers so the application can see the original client
scheme and address.  Any client that can reach the application directly
can also forge those headers, so they must only be trusted when the
direct peer is a known proxy.

Configure the trusted proxy addresses on the application::

    app = Application(trusted_proxies=["10.0.0.2", "172.16.0.0/12"])

``"*"`` trusts every peer (useful for local development, never for
production).  Defaults to trusting no peers, which means forwarded
headers are ignored unless explicitly configured.
"""
from __future__ import annotations

import ipaddress

__all__ = ["TrustedProxies", "parse_proxy_list"]


def parse_proxy_list(values) -> set[str]:
    """Normalize a list of proxy specs into a set of CIDR/host strings."""
    if isinstance(values, str):
        values = [values]
    normalized: set[str] = set()
    for value in values or []:
        value = str(value).strip()
        if not value:
            continue
        normalized.add(value)
    return normalized


class TrustedProxies:
    def __init__(self, proxies=None) -> None:
        self.proxies = parse_proxy_list(proxies)
        self._networks: list[ipaddress._BaseNetwork] = []
        self._hosts: set[str] = set()
        for spec in self.proxies:
            if spec == "*":
                self._trust_all = True
                continue
            try:
                self._networks.append(ipaddress.ip_network(spec, strict=False))
            except ValueError:
                # Not a valid CIDR; treat as a bare hostname/IP string.
                self._hosts.add(spec)

    @property
    def trust_all(self) -> bool:
        return getattr(self, "_trust_all", False)

    def allows(self, client_host: str | None) -> bool:
        if self.trust_all:
            return True
        if not client_host:
            return False
        client_host = client_host.split("%", 1)[0]
        if client_host in self._hosts:
            return True
        try:
            addr = ipaddress.ip_address(client_host)
        except ValueError:
            return False
        return any(addr in network for network in self._networks)


# A module-level singleton for the "trust nobody" default.
_UNTRUSTED = TrustedProxies(None)


def default_trusted_proxies() -> TrustedProxies:
    return _UNTRUSTED
