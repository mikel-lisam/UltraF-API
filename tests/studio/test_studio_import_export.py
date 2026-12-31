from ultraf.studio.integrations import import_postman, to_curl


def test_postman_and_curl():
    document = {"item": [{"name": "Hello", "request": {"method": "GET", "url": "https://example.com"}}]}
    assert import_postman(document)[0]["name"] == "Hello"
    assert "curl" in to_curl({"method": "GET", "url": "https://example.com"})
