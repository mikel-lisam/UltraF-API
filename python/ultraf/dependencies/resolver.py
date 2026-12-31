from .injection import invoke, resolve_dependency


class DependencyResolver:
    def __init__(self) -> None:
        self.cache: dict[object, object] = {}

    async def resolve(self, dependency, request):
        return await resolve_dependency(dependency, request, self.cache)

    async def call(self, endpoint, request):
        return await invoke(endpoint, request, self.cache)
