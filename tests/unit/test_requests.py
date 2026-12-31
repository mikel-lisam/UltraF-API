import asyncio

from ultraf.requests import Request


def test_request_json_and_headers():
    request = Request("POST", "/echo?x=1", headers={"Content-Type": "application/json"}, body=b'{"a": 1}')
    assert request.headers["content-type"] == "application/json"
    assert request.query_params["x"] == "1"
    assert asyncio.run(request.json()) == {"a": 1}

def test_cookie_parsing():
    request = Request(headers={"cookie": "session=abc; theme=dark"})
    assert request.cookies == {"session": "abc", "theme": "dark"}
