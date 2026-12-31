"""Asynchronous in-process test client."""
from .client import Client


class AsyncClient(Client):
    async def request(self, method: str, url: str, **kwargs):
        request = self._make_request(method, url, **kwargs)
        return await self._handle(request)

    async def __aenter__(self):
        await self.app.startup()
        self._managed_lifespan = True
        return self

    async def __aexit__(self, exc_type, exc, traceback) -> None:
        await self.app.shutdown()
        self._managed_lifespan = False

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

    async def options(self, url: str, **kwargs):
        return await self.request("OPTIONS", url, **kwargs)

    async def head(self, url: str, **kwargs):
        return await self.request("HEAD", url, **kwargs)


__all__ = ["AsyncClient"]
