"""WSGI adapter for UltraF applications."""
import asyncio
from .request import request_from_environ
from .response import response_to_wsgi

class WSGIAdapter:
    def __init__(self, app) -> None:
        self.app = app

    def __call__(self, environ, start_response):
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
        except ValueError:
            length = 0
        body = environ["wsgi.input"].read(length) if length else b""
        request = request_from_environ(environ, body)
        response = asyncio.run(self.app.handle(request))
        status, headers, content = response_to_wsgi(response)
        start_response(f"{status} {__import__('http').HTTPStatus(status).phrase}", headers)
        return [content]

    def wsgi(self):
        return self
