"""GET/PUT /studio/settings contract."""


def test_settings_report_limits_and_never_leak_secret(studio_client):
    response = studio_client.get("/studio/settings")
    assert response.status_code == 200
    payload = response.json()
    assert payload["max_history"] == 1000
    assert payload["max_response_bytes"] == 1024 * 1024
    assert payload["max_execution_seconds"] == 30
    assert payload["csrf_enabled"] is True
    assert "secret_key" not in payload


def test_settings_put_applies_validated_patch(studio_client):
    response = studio_client.put("/studio/settings", json={"max_history": 25})
    assert response.status_code == 200
    assert response.json()["max_history"] == 25
    # Persisted on the live config, not just echoed back.
    assert studio_client.get("/studio/settings").json()["max_history"] == 25


def test_settings_put_rejects_unknown_and_mistyped_keys(studio_client):
    assert studio_client.put("/studio/settings", json={"bogus": 1}).status_code == 400
    assert (
        studio_client.put("/studio/settings", json={"max_response_bytes": "big"}).status_code
        == 400
    )
    assert (
        studio_client.put("/studio/settings", json={"port": 70000}).status_code == 400
    )


def test_settings_put_refuses_auth_without_authenticator(studio_client):
    # The fixture app has authentication disabled and no authenticator:
    # enabling it would lock everyone out, so the API must refuse.
    response = studio_client.put(
        "/studio/settings", json={"authentication_required": True}
    )
    assert response.status_code == 400
    assert studio_client.get("/studio/settings").json()["authentication_required"] is False
