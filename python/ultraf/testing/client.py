"""Synchronous in-process test client.

The client owns a dedicated event-loop thread for its lifetime.  Requests are
dispatched onto that loop instead of creating a fresh ``asyncio.run`` per
request, so applications with loop-bound async resources (connection pools,
locks, semaphores) keep them valid across requests.
"""
from __future__ import annotations

import asyncio
import json as json_module
import threading
from urllib.parse import urlencode

from ultraf.requests import Request


class Client:
    __test__ = False

    def __init__(self, app, base_url: str = "http://testserver", raise_server_exceptions: bool = True) -> None:
        self.app = app
        self.base_url = base_url.rstrip("/")
        self.raise_server_exceptions = raise_server_exceptions
        self._managed_lifespan = False
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None
        self._closed = False

    # -- event-loop thread -------------------------------------------------
    def _ensure_loop(self) -> asyncio.AbstractEventLoop:
        if self._loop is None or self._loop.is_closed():
            loop = asyncio.new_event_loop()
            self._loop = loop
            self._thread = threading.Thread(
                target=self._run_loop, args=(loop,), name="ultraf-test-client", daemon=True
            )
            self._thread.start()
        return self._loop

    @staticmethod
    def _run_loop(loop: asyncio.AbstractEventLoop) -> None:
        asyncio.set_event_loop(loop)
        loop.run_forever()

    def _submit(self, coroutine):
        loop = self._ensure_loop()
        future = asyncio.run_coroutine_threadsafe(coroutine, loop)
        return future.result()

    def close(self) -> None:
        """Stop the client's event-loop thread."""
        if self._closed:
            return
        self._closed = True
        if self._loop is not None:
            self._loop.call_soon_threadsafe(self._loop.stop)
        if self._thread is not None:
            self._thread.join(timeout=5)
        self._loop = None
        self._thread = None

    # -- request construction ---------------------------------------------
    def _make_request(self, method: str, url: str, *, params=None, data=None, json=None,
                      headers=None, content=None, cookies=None, **kwargs) -> Request:
        headers = dict(headers or {})
        if cookies:
            headers["cookie"] = "; ".join(f"{key}={value}" for key, value in cookies.items())
        if json is not None:
            content = json_module.dumps(json).encode()
            headers.setdefault("content-type", "application/json")
        elif data is not None:
            content = urlencode(data, doseq=True).encode()
            headers.setdefault("content-type", "application/x-www-form-urlencoded")
        elif isinstance(content, str):
            content = content.encode()
        if params:
            url += ("&" if "?" in url else "?") + urlencode(params, doseq=True)
        request = Request(
            method,
            self.base_url + url if url.startswith("/") else url,
            headers=headers,
            body=content or b"",
        )
        request._raise_server_exceptions = self.raise_server_exceptions
        return request

    async def _handle(self, request: Request):
        if not self._managed_lifespan:
            await self.app.startup()
        try:
            response = await self.app.handle(request)
            # Materialize streaming bodies: test callers read response.body
            # directly, and a streaming response's body is an empty
            # placeholder until its iterator is consumed.  Consuming here
            # means the later ASGI drive in _send_response sends no more
            # chunks, which is fine because it discards messages and exists
            # only to run attached background tasks.
            collect = getattr(response, "collect_body", None)
            if collect is not None and getattr(response, "body_iterator", None) is not None:
                response.body = await collect()
            # Drive the response through its ASGI __call__ so attached
            # background tasks execute, matching real server behavior.
            await self._send_response(request, response)
            return response
        finally:
            if not self._managed_lifespan:
                await self.app.shutdown()

    async def _send_response(self, request: Request, response):
        """Invoke the response's ASGI __call__ to run background tasks."""
        if getattr(response, "background", None) is None:
            return
        scope = {
            "type": "http",
            "method": request.method,
            "path": request.path,
            "headers": [],
        }

        async def receive():
            return {"type": "http.disconnect"}

        async def send(message):
            pass

        await response(scope, receive, send)

    def request(self, method: str, url: str, **kwargs):
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            pass
        else:
            raise RuntimeError("Use AsyncClient inside an asynchronous test")
        request = self._make_request(method, url, **kwargs)
        return self._submit(self._handle(request))

    def __enter__(self):
        self._submit(self.app.startup())
        self._managed_lifespan = True
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self._submit(self.app.shutdown())
        self._managed_lifespan = False
        self.close()

    def get(self, url: str, **kwargs):
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs):
        return self.request("POST", url, **kwargs)

    def put(self, url: str, **kwargs):
        return self.request("PUT", url, **kwargs)

    def patch(self, url: str, **kwargs):
        return self.request("PATCH", url, **kwargs)

    def delete(self, url: str, **kwargs):
        return self.request("DELETE", url, **kwargs)

    def options(self, url: str, **kwargs):
        return self.request("OPTIONS", url, **kwargs)

    def head(self, url: str, **kwargs):
        return self.request("HEAD", url, **kwargs)


TestClient = Client

__all__ = ["Client", "TestClient"]
