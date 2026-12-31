from ultraf import Application
from ultraf.interfaces.asgi import ASGIAdapter
from ultraf.interfaces.wsgi import WSGIAdapter


def test_protocol_adapters():
    app = Application()
    assert callable(ASGIAdapter(app))
    assert callable(WSGIAdapter(app))
