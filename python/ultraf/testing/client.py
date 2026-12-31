"""Synchronous in-process test client."""
from __future__ import annotations

import asyncio
import json as json_module
from urllib.parse import urlencode

from ultraf.requests import Request


class Client:
    __test__ = False

    def __init__(self, app, base_url: str = "http://testserver", raise_server_exceptions: bool = True) -> None:
        self.app = app
        self.base_url = base_url.rstrip("/")
        self.raise_server_exceptions = raise_server_exceptions
        self._managed_lifespan = False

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
        return Request(
            method,
            self.base_url + url if url.startswith("/") else url,
            headers=headers,
            body=content or b"",
        )

    async def _handle(self, request: Request):
        if not self._managed_lifespan:
            await self.app.startup()
        try:
            return await self.app.handle(request)
        finally:
            if not self._managed_lifespan:
                await self.app.shutdown()

    def request(self, method: str, url: str, **kwargs):
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            pass
        else:
            raise RuntimeError("Use AsyncClient inside an asynchronous test")
        request = self._make_request(method, url, **kwargs)
        return asyncio.run(self._handle(request))

    def __enter__(self):
        asyncio.run(self.app.startup())
        self._managed_lifespan = True
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        asyncio.run(self.app.shutdown())
        self._managed_lifespan = False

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
