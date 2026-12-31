from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac

import pytest

from ultraf import Application
from ultraf.middleware import CORSMiddleware
from ultraf.observability.health import HealthRegistry, HealthStatus
from ultraf.security import JWT, TrustedHosts
from ultraf.testing import TestClient


def cors_app(origins, *, credentials=False):
    app = Application()
    app.middleware.add(
        CORSMiddleware, allow_origins=origins, allow_credentials=credentials
    )

    @app.get("/")
    def index():
        return {"ok": True}

    return app


def test_cors_requires_explicit_origins_and_never_reflects_wildcard_credentials():
    with pytest.raises(ValueError, match="wildcard"):
        CORSMiddleware(allow_origins=["*"], allow_credentials=True)

    wildcard = TestClient(cors_app(["*"])).get(
        "/", headers={"origin": "https://any.example"}
    )
    assert wildcard.headers["access-control-allow-origin"] == "*"

    allowed = TestClient(cors_app(["https://allowed.example"], credentials=True)).get(
        "/", headers={"origin": "https://allowed.example"}
    )
    assert allowed.headers["access-control-allow-origin"] == "https://allowed.example"
    assert allowed.headers["access-control-allow-credentials"] == "true"

    denied = TestClient(cors_app(["https://allowed.example"], credentials=True)).get(
        "/", headers={"origin": "https://denied.example"}
    )
    assert "access-control-allow-origin" not in denied.headers


def test_trusted_hosts_reject_malformed_values_and_empty_allowlist():
    hosts = TrustedHosts(["api.example.com"])
    assert hosts.allows("API.EXAMPLE.COM.:443")
    assert not TrustedHosts().allows("api.example.com")
    for value in (
        "api.example.com@evil.example",
        "evil.example@api.example.com",
        "api.example.com/path",
        "api.example.com:invalid",
        "api.example.com evil",
        "::1",
    ):
        assert not hosts.allows(value), value
    assert TrustedHosts(allow_any=True).allows("api.example.com")
    assert TrustedHosts("api.example.com").allows("api.example.com")
    assert CORSMiddleware(allow_origins="https://allowed.example").allow_origins == {
        "https://allowed.example"
    }


def test_jwt_rejects_non_finite_time_claims_even_with_valid_signature():
    header = base64.urlsafe_b64encode(b'{"alg":"HS256","typ":"JWT"}').rstrip(b"=").decode()
    payload = base64.urlsafe_b64encode(b'{"exp":NaN}').rstrip(b"=").decode()
    signing = f"{header}.{payload}"
    signature = base64.urlsafe_b64encode(
        hmac.new(b"secret", signing.encode("ascii"), hashlib.sha256).digest()
    ).rstrip(b"=").decode()
    with pytest.raises(ValueError):
        JWT("secret").decode(f"{signing}.{signature}")


def test_health_mapping_requires_explicit_healthy_status():
    ambiguous = HealthRegistry()
    ambiguous.register("details", lambda: {"error": "failed"})
    assert asyncio.run(ambiguous.run())["status"] == "degraded"

    healthy = HealthRegistry()
    healthy.register("details", lambda: {"status": "ok", "detail": "connected"})
    healthy.register("dataclass", lambda: HealthStatus(status="ok"))
    result = asyncio.run(healthy.run())
    assert result["status"] == "ok"
    assert result["checks"]["dataclass"] == "ok"
