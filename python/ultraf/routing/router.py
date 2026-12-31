"""Route collection, registration, and matching."""
from __future__ import annotations

from .route import Route


class Router:
    def __init__(self, prefix: str = "") -> None:
        self.prefix = prefix.rstrip("/")
        self.routes: list[Route] = []

    def add_route(self, path: str, endpoint, methods=None, name: str | None = None, **kwargs) -> Route:
        full_path = self.prefix + (path if path.startswith("/") else "/" + path)
        route = Route(full_path, endpoint, methods=methods, name=name, **kwargs)
        self.routes.append(route)
        return route

    def add(self, route: Route) -> Route:
        self.routes.append(route)
        return route

    def match(self, method: str, path: str):
        path_exists = False
        allowed: set[str] = set()
        for route in self.routes:
            if route.regex.match(path):
                path_exists = True
                allowed.update(route.methods)
                if "GET" in route.methods:
                    allowed.add("HEAD")
            params = route.matches(method, path)
            if params is not None:
                return route, params
        if path_exists:
            return None, {"allowed_methods": sorted(allowed)}
        return None, None

    def route(self, path: str, methods=None, **kwargs):
        def decorator(endpoint):
            self.add_route(path, endpoint, methods=methods, **kwargs)
            return endpoint

        return decorator

    def api_route(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods, **kwargs)

    def get(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods or ["GET"], **kwargs)

    def post(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods or ["POST"], **kwargs)

    def put(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods or ["PUT"], **kwargs)

    def patch(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods or ["PATCH"], **kwargs)

    def delete(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods or ["DELETE"], **kwargs)

    def options(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods or ["OPTIONS"], **kwargs)

    def head(self, path: str, methods=None, **kwargs):
        return self.route(path, methods=methods or ["HEAD"], **kwargs)

    def include_router(self, router: Router, prefix: str = "") -> None:
        normalized_prefix = f"/{prefix.strip('/')}" if prefix.strip("/") else ""
        inherited_tags = list(getattr(router, "tags", []) or [])
        inherited_dependencies = list(getattr(router, "dependencies", []) or [])
        for route in router.routes:
            metadata = dict(route.metadata)
            metadata["tags"] = inherited_tags + route.tags
            metadata["dependencies"] = inherited_dependencies + route.dependencies
            self.add_route(
                normalized_prefix + route.path,
                route.endpoint,
                methods=route.methods,
                name=route.name,
                include_in_schema=route.include_in_schema,
                status_code=route.status_code,
                **metadata,
            )

    def url_path_for(self, name: str, **params) -> str:
        for route in self.routes:
            if route.name == name:
                return route.url_path_for(**params)
        raise KeyError(name)


__all__ = ["Router"]
