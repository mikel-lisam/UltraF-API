"""Studio request security is enforced at the application boundary."""
from ultraf.studio import StudioConfig, create_studio_app
from ultraf.studio.authentication import StudioAuthenticator
from ultraf.testing import TestClient


def test_default_studio_configuration_fails_closed_for_api_routes():
    app = create_studio_app(config=StudioConfig(storage_path=":memory:"))
    client = TestClient(app)
    assert client.get("/studio/health").status_code == 200
    assert client.get("/studio/settings").status_code == 401


def test_studio_bearer_token_and_origin_policy():
    authenticator = StudioAuthenticator({"ada": "password"})
    app = create_studio_app(
        config=StudioConfig(
            storage_path=":memory:",
            allowed_origins=["https://studio.example"],
        ),
        authenticator=authenticator,
    )
    client = TestClient(app)
    login = client.post(
        "/studio/auth/token", json={"username": "ada", "password": "password"}
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"authorization": f"Bearer {token}"}
    assert client.get("/studio/settings", headers=headers).status_code == 200
    assert client.get(
        "/studio/settings", headers={**headers, "origin": "https://studio.example"}
    ).status_code == 200
    assert client.get(
        "/studio/settings", headers={**headers, "origin": "https://evil.example"}
    ).status_code == 403
