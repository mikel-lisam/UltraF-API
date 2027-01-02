"""Application(studio=...) embeds the Studio under /studio."""
import pytest
from ultraf import Application
from ultraf.studio import StudioApplication, StudioConfig
from ultraf.testing import TestClient


def _app(**config_kwargs):
    config_kwargs.setdefault("storage_path", ":memory:")
    config_kwargs.setdefault("authentication_required", False)
    app = Application(studio=StudioConfig(**config_kwargs))

    @app.get("/hello")
    async def hello(request):
        return {"ok": True}

    return app


def test_embedded_studio_serves_settings_and_spa_routes():
    client = TestClient(_app())
    assert client.get("/hello").status_code == 200
    assert client.get("/studio/settings").status_code == 200
    # SPA deep links fall back to the app shell instead of a JSON 404.
    page = client.get("/studio/explorer")
    assert page.status_code == 200
    assert page.headers["content-type"].startswith("text/html")
    # Missing files still 404 honestly.
    assert client.get("/studio/missing.png").status_code == 404


def test_mount_studio_is_idempotent_and_exposed():
    app = _app()
    studio = app.mount_studio()
    assert isinstance(studio, StudioApplication)
    assert app.studio_app is studio
    assert app.mount_studio() is studio


def test_studio_env_var_selects_mode(monkeypatch):
    monkeypatch.setenv("ULTRAF_STUDIO", "development")
    assert Application()._studio_spec == "development"
    monkeypatch.setenv("ULTRAF_STUDIO", "0")
    assert Application()._studio_spec is None
    monkeypatch.setenv("ULTRAF_STUDIO", "production")
    assert Application()._studio_spec == "production"
    # Explicit constructor argument wins over the environment.
    assert Application(studio=False)._studio_spec is None


def test_production_studio_fails_fast_without_credentials(monkeypatch):
    monkeypatch.delenv("ULTRAF_STUDIO_USERNAME", raising=False)
    monkeypatch.delenv("ULTRAF_STUDIO_PASSWORD", raising=False)
    app = Application(studio="production")
    with pytest.raises(ValueError, match="no authenticator is configured"):
        app.mount_studio()


def test_production_studio_uses_env_credentials(monkeypatch):
    monkeypatch.setenv("ULTRAF_STUDIO_USERNAME", "ada")
    monkeypatch.setenv("ULTRAF_STUDIO_PASSWORD", "correct-horse")
    app = Application(studio="production")
    studio = app.mount_studio()
    assert studio.authenticator is not None
