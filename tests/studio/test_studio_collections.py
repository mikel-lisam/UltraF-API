def test_collection_crud(studio_client):
    created = studio_client.post("/studio/collections", json={"name": "A"}).json()
    assert studio_client.get(f"/studio/collections/{created['id']}").json()["name"] == "A"
    assert studio_client.delete(f"/studio/collections/{created['id']}").json()["deleted"]
