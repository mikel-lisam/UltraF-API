from contextlib import asynccontextmanager


class DependencyScope:
    def __init__(self) -> None:
        self.values: dict[str, object] = {}

    @asynccontextmanager
    async def scope(self):
        yield self.values
        self.values.clear()
