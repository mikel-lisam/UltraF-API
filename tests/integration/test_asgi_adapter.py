from ultraf.interfaces.asgi import ASGIAdapter


def test_asgi_adapter_has_callable():
    from ultraf import Application
    adapter = ASGIAdapter(Application())
    assert callable(adapter)
    assert callable(adapter.asgi())
