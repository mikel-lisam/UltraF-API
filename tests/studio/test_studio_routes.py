def test_studio_health_and_collections(studio_client):
    assert studio_client.get("/studio/health").status_code == 200
    response = studio_client.post("/studio/collections", json={"name": "Demo"})
    assert response.status_code == 201
    assert studio_client.get("/studio/collections").json()[0]["name"] == "Demo"
