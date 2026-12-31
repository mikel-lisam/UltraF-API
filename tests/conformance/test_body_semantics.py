import asyncio

from ultraf.requests import Request


def test_body_semantics():
    request = Request("POST", body=b"hello")
    assert asyncio.run(request.body()) == b"hello"
    assert asyncio.run(request.text()) == "hello"
