"""Application object tying routing, middleware, and lifecycle together."""
from collections.abc import Callable
from ultraf.requests import Request
from ultraf.responses import Response, JSONResponse, TextResponse
from ultraf.exceptions import HTTPException, ValidationException, UltraFException
from ultraf.dependencies.injection import invoke
from ultraf.middleware import MiddlewareManager
from ultraf.routing import Router
from .state import State
from .lifespan import Lifespan

class Application:
    def __init__(self, *, debug: bool = False, title: str = "UltraF",
                 version: str = "0.1.0", routes=None, middleware=None,
                 state: dict | None = None, **kwargs) -> None:
        self.debug = debug
        self.title = title
        self.version = version
        self.router = Router()
        self.middleware = MiddlewareManager()
        self.state = State(**(state or {}))
        self.lifespan = Lifespan(self)
        self.exception_handlers: dict[type, Callable] = {}
        self.config = dict(kwargs)
        for route in routes or []:
            self.router.add(route)
        for item in middleware or []:
            self.middleware.add(item)

    @property
    def routes(self):
        return self.router.routes

    def add_route(self, path: str, endpoint: Callable, methods=None, **kwargs):
        return self.router.add_route(path, endpoint, methods=methods, **kwargs)

    def route(self, path: str, methods=None, **kwargs):
        return self.router.route(path, methods=methods, **kwargs)

    def get(self, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or ["GET"], **kwargs)
        return self.router.get(path, methods=methods, **kwargs)

    def post(self, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or ["POST"], **kwargs)
        return self.router.post(path, methods=methods, **kwargs)

    def put(self, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or ["PUT"], **kwargs)
        return self.router.put(path, methods=methods, **kwargs)

    def patch(self, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or ["PATCH"], **kwargs)
        return self.router.patch(path, methods=methods, **kwargs)

    def delete(self, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or ["DELETE"], **kwargs)
        return self.router.delete(path, methods=methods, **kwargs)

    def options(self, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or ["OPTIONS"], **kwargs)
        return self.router.options(path, methods=methods, **kwargs)

    def head(self, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or ["HEAD"], **kwargs)
        return self.router.head(path, methods=methods, **kwargs)

    def include_router(self, router, prefix: str = "") -> None:
        self.router.include_router(router, prefix=prefix)

    def add_middleware(self, middleware, *args, **kwargs):
        return self.middleware.add(middleware, *args, **kwargs)

    def on_event(self, event: str):
        if event == "startup":
            return self.lifespan.on_startup
        if event == "shutdown":
            return self.lifespan.on_shutdown
        raise ValueError(event)

    def add_exception_handler(self, exception_type, handler):
        self.exception_handlers[exception_type] = handler
        return handler

    async def startup(self) -> None:
        await self.lifespan.startup()

    async def shutdown(self) -> None:
        await self.lifespan.shutdown()

    async def _endpoint_response(self, request: Request, route) -> Response:
        try:
            result = await invoke(route.endpoint, request)
            if isinstance(result, Response):
                return result
            if result is None:
                return JSONResponse(None)
            if isinstance(result, (dict, list, int, float, bool)):
                return JSONResponse(result)
            if isinstance(result, bytes):
                return Response(result)
            return TextResponse(str(result))
        except HTTPException as exc:
            handler = self.exception_handlers.get(type(exc))
            if handler:
                return await handler(request, exc)
            return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)
        except ValidationException as exc:
            return JSONResponse({"detail": exc.errors}, status_code=exc.status_code)
        except UltraFException as exc:
            handler = self.exception_handlers.get(type(exc))
            if handler:
                return await handler(request, exc)
            return JSONResponse({"detail": exc.message, "details": exc.details}, status_code=exc.status_code)
        except Exception as exc:
            handler = self.exception_handlers.get(type(exc))
            if handler:
                return await handler(request, exc)
            if self.debug:
                return JSONResponse({"detail": str(exc), "type": type(exc).__name__}, status_code=500)
            return JSONResponse({"detail": "Internal Server Error"}, status_code=500)

    async def handle(self, request: Request) -> Response:
        request.app = self
        route, params = self.router.match(request.method, request.path)
        if route is None:
            if params and "allowed_methods" in params:
                return JSONResponse({"detail": "Method Not Allowed"}, status_code=405,
                                    headers={"allow": ", ".join(params["allowed_methods"])})
            return JSONResponse({"detail": "Not Found"}, status_code=404)
        request.path_params = params
        async def final_handler(req):
            return await self._endpoint_response(req, route)
        handler = self.middleware.wrap(final_handler)
        return await handler(request)

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await self.startup()
                    await send({"type": "lifespan.startup.complete"})
                elif message["type"] == "lifespan.shutdown":
                    await self.shutdown()
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        if scope["type"] != "http":
            return
        body = b""
        while True:
            message = await receive()
            body += message.get("body", b"")
            if not message.get("more_body", False):
                break
        headers = {k.decode().lower(): v.decode() for k, v in scope.get("headers", [])}
        query = scope.get("query_string", b"").decode()
        request = Request(scope["method"], scope.get("path", "/") + (("?" + query) if query else ""),
                          headers=headers, body=body)
        response = await self.handle(request)
        await response(scope, receive, send)
