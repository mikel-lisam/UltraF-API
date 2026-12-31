"""Embedded Studio static assets are available without exposing the filesystem."""
from ultraf.testing import TestClient


def test_studio_index_logo_and_manifest_are_served(studio_app):
    client = TestClient(studio_app)
    index = client.get("/studio")
    assert index.status_code == 200
    assert index.headers["content-type"].startswith("text/html")
    assert b"ultra-f-api.png" in index.body
    logo = client.get("/studio/ultra-f-api.png")
    assert logo.status_code == 200
    assert logo.headers["content-type"] == "image/png"
    assert logo.body.startswith(b"\x89PNG")
    assert client.get("/studio/manifest.json").status_code == 200


def test_studio_asset_traversal_is_not_served(studio_app):
    response = TestClient(studio_app).get("/studio/%2e%2e/%2e%2e/etc/passwd")
    assert response.status_code == 404
    assert response.json() == {"detail": "Asset not found"}
