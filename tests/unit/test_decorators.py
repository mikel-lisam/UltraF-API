from ultraf.decorators import get, websocket


def test_http_decorator_metadata():
    @get("/items")
    def items():
        return []
    assert items.__ultraf_route__["path"] == "/items"
    assert items.__ultraf_route__["methods"] == ["GET"]

def test_websocket_decorator_metadata():
    @websocket("/ws")
    def socket():
        return None
    assert socket.__ultraf_websocket__["path"] == "/ws"
