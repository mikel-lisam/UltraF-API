from ultraf.interfaces.asgi import ASGIAdapter
from ultraf import Application

def test_asgi_compatibility():
    assert callable(ASGIAdapter(Application()))
