"""Synchronous in-process test client."""
import asyncio
from ultraf.requests import Request

class Client:
    __test__ = False

    def __init__(self, app, base_url: str = "http://testserver", raise_server_exceptions: bool = True) -> None:
        self.app = app
        self.base_url = base_url.rstrip("/")
        self.raise_server_exceptions = raise_server_exceptions

    def request(self, method: str, url: str, *, params=None, data=None, json=None,
                headers=None, content=None, cookies=None, **kwargs):
        headers = dict(headers or {})
        if cookies:
            headers["cookie"] = "; ".join(f"{k}={v}" for k, v in cookies.items())
        if json is not None:
            import json as json_module
            content = json_module.dumps(json).encode()
            headers.setdefault("content-type", "application/json")
        elif data is not None:
            from urllib.parse import urlencode
            content = urlencode(data).encode()
            headers.setdefault("content-type", "application/x-www-form-urlencoded")
        elif isinstance(content, str):
            content = content.encode()
        if params:
            from urllib.parse import urlencode
            url += ("&" if "?" in url else "?") + urlencode(params, doseq=True)
        request = Request(method, self.base_url + url if url.startswith("/") else url,
                          headers=headers, body=content or b"")
        async def run():
            await self.app.startup()
            try:
                return await self.app.handle(request)
            finally:
                await self.app.shutdown()
        try:
            return asyncio.run(run())
        except RuntimeError:
            # Keep a useful error for accidental use inside an active event loop.
            raise RuntimeError("Use AsyncClient inside an asynchronous test")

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
