"""WSGI adapter for UltraF applications."""
import asyncio
import threading
from collections.abc import AsyncIterable
from http import HTTPStatus

from ultraf.responses import JSONResponse

from .request import request_from_environ
from .response import response_to_wsgi


class WSGIAdapter:
    """Expose an UltraF application as a WSGI callable.

    A dedicated event-loop thread is started on first use so every request
    shares one loop.  Creating a fresh loop per request would invalidate
    loop-bound async resources between requests.
    """

    def __init__(self, app) -> None:
        self.app = app
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()

    def _ensure_loop(self) -> asyncio.AbstractEventLoop:
        with self._lock:
            if self._loop is None or self._loop.is_closed():
                loop = asyncio.new_event_loop()
                self._loop = loop
                self._thread = threading.Thread(
                    target=self._run_loop, args=(loop,), name="ultraf-wsgi", daemon=True
                )
                self._thread.start()
            return self._loop

    @staticmethod
    def _run_loop(loop: asyncio.AbstractEventLoop) -> None:
        asyncio.set_event_loop(loop)
        loop.run_forever()

    def close(self) -> None:
        """Stop the adapter's event-loop thread."""
        with self._lock:
            if self._loop is not None:
                self._loop.call_soon_threadsafe(self._loop.stop)
            thread = self._thread
        if thread is not None:
            thread.join(timeout=5)
        with self._lock:
            self._loop = None
            self._thread = None

    def __call__(self, environ, start_response):
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
        except ValueError:
            length = 0
        # Enforce the same request-body limit as the ASGI adapter so a WSGI
        # deployment is not exposed to unbounded memory consumption.
        maximum_body = int(
            getattr(self.app, "config", {}).get("max_request_bytes", 10 * 1024 * 1024)
        )
        if length > maximum_body:
            response = JSONResponse({"detail": "Request body too large"}, status_code=413)
            start_response(f"413 {HTTPStatus(413).phrase}", [("Content-Type", "application/json")])
            return [response.body]
        body = environ["wsgi.input"].read(length) if length else b""
        request = request_from_environ(environ, body)
        loop = self._ensure_loop()
        future = asyncio.run_coroutine_threadsafe(self.app.handle(request), loop)
        response = future.result()
        if isinstance(getattr(response, "body_iterator", None), AsyncIterable):
            collect = getattr(response, "collect_body", None)
            if collect is not None:
                collected = asyncio.run_coroutine_threadsafe(collect(), loop)
                response.body = collected.result()
        status, headers, content = response_to_wsgi(response)
        start_response(f"{status} {HTTPStatus(status).phrase}", headers)
        return [content]

    def wsgi(self):
        return self
