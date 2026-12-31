def test_environment_crud(studio_client):
    created = studio_client.post("/studio/environments", json={"name": "dev", "variables": {"HOST": "localhost"}}).json()
    assert studio_client.get(f"/studio/environments/{created['id']}").json()["variables"]["HOST"] == "localhost"
    assert studio_client.delete(f"/studio/environments/{created['id']}").json()["deleted"]
