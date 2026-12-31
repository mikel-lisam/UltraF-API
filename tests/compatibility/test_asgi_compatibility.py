from ultraf import Application
from ultraf.interfaces.asgi import ASGIAdapter


def test_asgi_compatibility():
    assert callable(ASGIAdapter(Application()))
