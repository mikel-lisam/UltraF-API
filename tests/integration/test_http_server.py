
def test_http_round_trip(app, client):
    response = client.get("/items/12")
    assert response.status_code == 200
    assert response.json() == {"id": 12}

def test_echo_request(app, client):
    response = client.post("/echo", json={"hello": "world"})
    assert response.json() == {"hello": "world"}
