from ultraf.responses import WebSocketResponse


def test_websocket_response():
    response = WebSocketResponse("ready")
    assert response.status_code == 200
    assert response.text == "ready"
