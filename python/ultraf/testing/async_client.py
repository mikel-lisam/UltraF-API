"""Asynchronous in-process test client."""
from .client import Client

class AsyncClient(Client):
    async def request(self, method: str, url: str, **kwargs):
        # Reuse request construction without invoking asyncio.run.
        import json as json_module
        from urllib.parse import urlencode
        from ultraf.requests import Request
        headers = dict(kwargs.get("headers") or {})
        content = kwargs.get("content")
        if kwargs.get("json") is not None:
            content = json_module.dumps(kwargs["json"]).encode()
            headers.setdefault("content-type", "application/json")
        elif kwargs.get("data") is not None:
            content = urlencode(kwargs["data"]).encode()
        elif isinstance(content, str):
            content = content.encode()
        params = kwargs.get("params")
        if params:
            url += ("&" if "?" in url else "?") + urlencode(params, doseq=True)
        request = Request(method, self.base_url + url if url.startswith("/") else url,
                          headers=headers, body=content or b"")
        await self.app.startup()
        try:
            return await self.app.handle(request)
        finally:
            await self.app.shutdown()

    async def get(self, url: str, **kwargs):
        return await self.request("GET", url, **kwargs)

    async def post(self, url: str, **kwargs):
        return await self.request("POST", url, **kwargs)

    async def put(self, url: str, **kwargs):
        return await self.request("PUT", url, **kwargs)

    async def patch(self, url: str, **kwargs):
        return await self.request("PATCH", url, **kwargs)

    async def delete(self, url: str, **kwargs):
        return await self.request("DELETE", url, **kwargs)
