"""Tests for trusted reverse-proxy header validation."""
import asyncio

from ultraf import Application
from ultraf.requests import Request
from ultraf.security.trusted_proxies import TrustedProxies, parse_proxy_list
from ultraf.testing import TestClient


def test_parse_proxy_list_normalizes():
    assert parse_proxy_list("10.0.0.1") == {"10.0.0.1"}
    assert parse_proxy_list(["10.0.0.1", "10.0.0.2"]) == {"10.0.0.1", "10.0.0.2"}


def test_trusted_proxies_default_trusts_nobody():
    guard = TrustedProxies(None)
    assert not guard.allows("10.0.0.1")
    assert not guard.allows(None)


def test_trusted_proxies_allows_configured_host():
    guard = TrustedProxies(["10.0.0.2"])
    assert guard.allows("10.0.0.2")
    assert not guard.allows("10.0.0.3")


def test_trusted_proxies_cidr_matching():
    guard = TrustedProxies(["172.16.0.0/12"])
    assert guard.allows("172.16.5.10")
    assert not guard.allows("10.0.0.1")


def test_trusted_proxies_trust_all():
    guard = TrustedProxies(["*"])
    assert guard.allows("10.0.0.1")
    assert guard.allows("1.2.3.4")


def test_scheme_ignores_forwarded_proto_when_untrusted():
    """By default, X-Forwarded-Proto is ignored (spoof-safe)."""
    request = Request(
        "GET",
        url="http://example.com/path",
        headers={"x-forwarded-proto": "https"},
    )
    assert request.scheme == "http"


def test_scheme_honors_forwarded_proto_when_trusted():
    request = Request(
        "GET",
        url="http://example.com/path",
        headers={"x-forwarded-proto": "https"},
        client=("10.0.0.2", 1234),
    )
    request._trusted_proxies = TrustedProxies(["10.0.0.2"])
    assert request.scheme == "https"


def test_scheme_uses_url_scheme_when_no_forwarded_header():
    request = Request("GET", url="https://example.com/path")
    assert request.scheme == "https"


def test_client_host_extraction():
    assert Request("GET", client=("1.2.3.4", 80)).client_host == "1.2.3.4"
    assert Request("GET").client_host is None


def test_application_sets_trusted_proxies_on_request():
    """The application wires its configured trusted proxies onto each request."""
    app = Application(trusted_proxies=["10.0.0.2"])

    captured = {}

    @app.get("/check")
    async def check(request):
        captured["proxies"] = request._trusted_proxies
        captured["scheme"] = request.scheme
        return {"scheme": request.scheme}

    client = TestClient(app)
    try:
        response = client.get(
            "/check",
            headers={"x-forwarded-proto": "https"},
        )
        assert response.status_code == 200
        # Test client connects from localhost, which is not a trusted proxy,
        # so the forwarded header must be ignored.
        assert captured["scheme"] == "http"
        assert captured["proxies"] is app.trusted_proxies
    finally:
        client.close()
