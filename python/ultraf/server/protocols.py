"""Server protocol definitions."""
from typing import Protocol


class Server(Protocol):
    async def serve(self) -> None: ...
    async def shutdown(self) -> None: ...

class ApplicationProtocol(Protocol):
    async def handle(self, request): ...
