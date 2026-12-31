from ultraf.interfaces.asgi import ASGIAdapter
from ultraf.interfaces.wsgi import WSGIAdapter
from ultraf import Application

def test_protocol_adapters():
    app = Application()
    assert callable(ASGIAdapter(app))
    assert callable(WSGIAdapter(app))
