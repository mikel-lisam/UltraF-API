"""Application object tying routing, middleware, lifecycle, and errors together."""
from __future__ import annotations

import contextlib
import logging
import os
import uuid
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from ultraf.dependencies.injection import invoke, maybe_await
from ultraf.exceptions import HTTPException, UltraFException, ValidationException
from ultraf.middleware import MiddlewareManager
from ultraf.middleware.limits import RateLimitMiddleware, RequestLimitsMiddleware
from ultraf.requests import Request
from ultraf.responses import JSONResponse, Response, TextResponse
from ultraf.routing import Router

from .lifespan import Lifespan
from .state import State

if TYPE_CHECKING:
    from ultraf.studio.application import StudioApplication

logger = logging.getLogger("ultraf.application")


class Application:
    def __init__(
        self,
        *,
        debug: bool = False,
        title: str = "UltraF",
        name: str | None = None,
        version: str = "1.0.0",
        description: str | None = None,
        routes=None,
        middleware=None,
        state: dict | None = None,
        studio=None,
        **kwargs,
    ) -> None:
        self.debug = debug
        self.title = title
        self.name = name or title
        self.version = version
        self.description = description
        # Embedded Studio: ``studio`` may be True, "development", "production",
        # a StudioConfig/dict, False (explicitly disabled), or None to fall
        # back to the ULTRAF_STUDIO environment variable.  The Studio app is
        # created lazily on the first /studio request (see mount_studio).
        self._studio_spec = self._resolve_studio_spec(studio)
        self._studio_app: StudioApplication | None = None
        self.studio = self._studio_spec
        self._websocket_routes: list[tuple[str, Callable]] = []
        self.router = Router()
        # Keep the manager as ``middleware`` for backwards compatibility.  It is
        # callable, so ``@app.middleware`` is also supported.
        self.middleware = MiddlewareManager()
        self.state = State(**(state or {}))
        self.lifespan = Lifespan(self)
        self.exception_handlers: dict[type, Callable] = {}
        self.dependency_overrides: dict[object, object] = {}
        self.config = dict(kwargs)
        # Trusted reverse-proxy addresses for X-Forwarded-* header validation.
        # Pass trusted_proxies=[...] to the application to honor forwarded
        # headers; defaults to trusting no peers.
        from ultraf.security.trusted_proxies import TrustedProxies, default_trusted_proxies

        raw_proxies = kwargs.get("trusted_proxies")
        self.trusted_proxies = (
            TrustedProxies(raw_proxies) if raw_proxies is not None else default_trusted_proxies()
        )
        self.config["trusted_proxies"] = list(self.trusted_proxies.proxies)
        self._started = False
        for route in routes or []:
            self.router.add(route)
        for item in middleware or []:
            self.middleware.add(item)
        # Enforce the documented security limits by default.  The limit
        # middleware is added last so it runs before user-supplied middleware.
        max_request_bytes = int(
            kwargs.get("max_request_bytes", kwargs.get("max_body_bytes", 10 * 1024 * 1024))
        )
        max_header_bytes = int(kwargs.get("max_header_bytes", 64 * 1024))
        self.config["max_request_bytes"] = max_request_bytes
        self.config["max_header_bytes"] = max_header_bytes
        self.middleware.add(RequestLimitsMiddleware(max_request_bytes, max_header_bytes))
        rate_limit_requests = kwargs.get("rate_limit_requests", 0)
        if rate_limit_requests:
            rate_window = int(kwargs.get("rate_limit_window_seconds", 60))
            self.middleware.add(
                RateLimitMiddleware(int(rate_limit_requests), rate_window)
            )
            self.config["rate_limit_requests"] = int(rate_limit_requests)
            self.config["rate_limit_window_seconds"] = rate_window

    @property
    def routes(self):
        return self.router.routes

    def add_route(self, path: str, endpoint: Callable, methods=None, **kwargs):
        return self.router.add_route(path, endpoint, methods=methods, **kwargs)

    def route(self, path: str, methods=None, **kwargs):
        return self.router.route(path, methods=methods, **kwargs)

    def api_route(self, path: str, methods=None, **kwargs):
        return self.router.api_route(path, methods=methods, **kwargs)

    def _method_route(self, method: str, path: str, endpoint=None, methods=None, **kwargs):
        if endpoint is not None:
            return self.add_route(path, endpoint, methods=methods or [method], **kwargs)
        return getattr(self.router, method.lower())(path, methods=methods, **kwargs)

    def get(self, path: str, endpoint=None, methods=None, **kwargs):
        return self._method_route("GET", path, endpoint, methods, **kwargs)

    def post(self, path: str, endpoint=None, methods=None, **kwargs):
        return self._method_route("POST", path, endpoint, methods, **kwargs)

    def put(self, path: str, endpoint=None, methods=None, **kwargs):
        return self._method_route("PUT", path, endpoint, methods, **kwargs)

    def patch(self, path: str, endpoint=None, methods=None, **kwargs):
        return self._method_route("PATCH", path, endpoint, methods, **kwargs)

    def delete(self, path: str, endpoint=None, methods=None, **kwargs):
        return self._method_route("DELETE", path, endpoint, methods, **kwargs)

    def options(self, path: str, endpoint=None, methods=None, **kwargs):
        return self._method_route("OPTIONS", path, endpoint, methods, **kwargs)

    def head(self, path: str, endpoint=None, methods=None, **kwargs):
        return self._method_route("HEAD", path, endpoint, methods, **kwargs)

    def include_router(self, router, prefix: str = "") -> None:
        self.router.include_router(router, prefix=prefix)

    # -- WebSocket routes ----------------------------------------------------
    def add_websocket_route(self, path_or_endpoint, endpoint: Callable | None = None):
        """Register a WebSocket handler for ``path`` (supports ``{param}`` segments).

        Accepts either ``add_websocket_route("/ws", handler)`` or a handler
        decorated with ``@ultraf.websocket("/ws")`` and no explicit path.
        """
        if endpoint is None:
            endpoint = path_or_endpoint
            spec = getattr(endpoint, "__ultraf_websocket__", None)
            if spec is None:
                raise ValueError(
                    "add_websocket_route requires a path or a handler decorated "
                    "with @ultraf.websocket"
                )
            path = spec["path"]
        else:
            path = path_or_endpoint
        self._websocket_routes.append((path, endpoint))
        return endpoint

    def websocket_route(self, path: str):
        """Decorator form of :meth:`add_websocket_route`."""

        def decorator(endpoint):
            self.add_websocket_route(path, endpoint)
            return endpoint

        return decorator

    @staticmethod
    def _match_websocket_path(template: str, path: str) -> dict | None:
        template_parts = [part for part in template.split("/") if part]
        path_parts = [part for part in path.split("/") if part]
        if len(template_parts) != len(path_parts):
            return None
        params: dict[str, str] = {}
        for template_part, path_part in zip(template_parts, path_parts, strict=True):
            if template_part.startswith("{") and template_part.endswith("}"):
                params[template_part[1:-1].split(":")[0]] = path_part
            elif template_part != path_part:
                return None
        return params

    async def websocket(self, scope, receive, send) -> None:
        """Handle one ASGI WebSocket scope (called by adapters and ``__call__``)."""
        from ultraf.websockets import WebSocket, WebSocketDisconnect

        path = scope.get("path", "")
        handler = None
        params: dict[str, str] = {}
        for template, endpoint in self._websocket_routes:
            matched = self._match_websocket_path(template, path)
            if matched is not None:
                handler, params = endpoint, matched
                break
        socket = WebSocket(scope, receive, send)
        if handler is None:
            await send(
                {
                    "type": "websocket.close",
                    "code": 1008,
                    "reason": "No WebSocket route registered for this path",
                }
            )
            return
        socket.path_params = params
        try:
            await maybe_await(handler(socket))
        except WebSocketDisconnect:
            pass
        except Exception:
            logger.exception("WebSocket handler failed for %s", path)
            if not socket.closed:
                with contextlib.suppress(Exception):
                    await socket.close(code=1011)

    # -- Embedded Studio -------------------------------------------------------
    @staticmethod
    def _resolve_studio_spec(studio):
        if studio is not None:
            return studio or None
        raw = os.environ.get("ULTRAF_STUDIO", "").strip().lower()
        if raw in {"", "0", "false", "off", "no"}:
            return None
        if raw in {"development", "dev"}:
            return "development"
        return "production"

    def _resolve_studio_config(self, spec):
        from ultraf.studio.config import StudioConfig

        if isinstance(spec, StudioConfig):
            return spec
        if isinstance(spec, dict):
            values = dict(spec)
            development = bool(values.pop("development", False))
            return StudioConfig.from_env(development=development, **values)
        if spec is True:
            return StudioConfig.from_env(development=bool(self.debug))
        if isinstance(spec, str) and spec.lower() in {"development", "dev"}:
            return StudioConfig.from_env(development=True)
        return StudioConfig.from_env()

    @property
    def studio_app(self):
        """The mounted Studio application, or None when not mounted yet."""
        return self._studio_app

    def mount_studio(self, config=None, authenticator=None) -> StudioApplication:
        """Mount the Studio UI and API under ``/studio`` on this application.

        ``config`` may be a StudioConfig, a dict of StudioConfig fields, or
        ``"development"``/``"production"``.  Requests to ``/studio/*`` are
        delegated to the mounted Studio application; every other path keeps
        behaving exactly as before.  Mounting is idempotent and returns the
        StudioApplication.
        """
        if self._studio_app is not None:
            return self._studio_app
        from ultraf.studio.application import create_studio_app

        if config is not None:
            resolved = self._resolve_studio_config(config)
        elif self._studio_spec:
            resolved = self._resolve_studio_config(self._studio_spec)
        else:
            resolved = self._resolve_studio_config("production")
        app = create_studio_app(self, config=resolved, authenticator=authenticator)
        self._studio_app = app
        self.studio = app
        return app

    def _ensure_studio(self) -> StudioApplication:
        if self._studio_app is None:
            return self.mount_studio()
        return self._studio_app

    def openapi(self) -> dict:
        from ultraf.openapi import OpenAPIGenerator

        return OpenAPIGenerator(self).generate()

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

    def exception_handler(self, exception_type):
        def decorator(handler):
            return self.add_exception_handler(exception_type, handler)

        return decorator

    def override_dependency(self, dependency, replacement):
        self.dependency_overrides[dependency] = replacement
        return replacement

    def clear_dependency_overrides(self) -> None:
        self.dependency_overrides.clear()

    async def startup(self) -> None:
        if self._started:
            return
        await self.lifespan.startup()
        self._started = True

    async def shutdown(self) -> None:
        if not self._started:
            return
        await self.lifespan.shutdown()
        self._started = False

    def _handler_for(self, exc: Exception):
        for cls in type(exc).__mro__:
            if cls in self.exception_handlers:
                return self.exception_handlers[cls]
        return None

    async def _error_response(self, request: Request, exc: Exception) -> Response:
        handler = self._handler_for(exc)
        if handler is not None:
            result = handler(request, exc)
            result = await maybe_await(result)
            if isinstance(result, Response):
                return result
            return self._make_response(result, None, request)
        if isinstance(exc, HTTPException):
            return JSONResponse(
                {"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers
            )
        if isinstance(exc, ValidationException):
            return JSONResponse({"detail": exc.errors}, status_code=exc.status_code)
        if isinstance(exc, UltraFException):
            return JSONResponse(
                {"detail": exc.message, "details": exc.details}, status_code=exc.status_code
            )
        request_id = request.state.get("request_id")
        logger.exception(
            "Unhandled application exception request_id=%s", request_id, exc_info=exc
        )
        if getattr(request, "_raise_server_exceptions", False):
            # The test client asked for unhandled exceptions to propagate so
            # tests fail loudly instead of silently receiving a 500 response.
            raise
        if self.debug:
            import traceback

            return JSONResponse(
                {
                    "detail": str(exc),
                    "type": type(exc).__name__,
                    "traceback": "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
                },
                status_code=500,
            )
        return JSONResponse({"detail": "Internal Server Error"}, status_code=500)

    @staticmethod
    def _semantic_status(request: Request, route, result: Any) -> int:
        if route is not None and route.status_code is not None:
            return int(route.status_code)
        method = request.method.upper()
        # POST defaults to 200 OK. Use an explicit ``status_code=201`` on the
        # route to signal resource creation; returning 201 for every POST
        # (including login, search, auth) is semantically incorrect.
        if method in {"PUT", "PATCH", "DELETE"} and result is None:
            return 204
        return 200

    def _make_response(self, result: Any, route, request: Request | None = None) -> Response:
        request = request or Request()
        if isinstance(result, Response):
            return result
        if isinstance(result, tuple) and len(result) == 2 and isinstance(result[1], int):
            result, status_code = result
            if isinstance(result, Response):
                result.status_code = status_code
                return result
            return self._response_with_status(result, status_code, request)
        status_code = self._semantic_status(request, route, result)
        return self._response_with_status(result, status_code, request)

    def _response_with_status(self, result: Any, status_code: int, request: Request) -> Response:
        if isinstance(result, Response):
            return result
        if result is None and status_code in {204, 304}:
            return Response(status_code=status_code)
        if result is None:
            return JSONResponse(None, status_code=status_code)
        if hasattr(result, "model_dump") or isinstance(result, (dict, list, int, float, bool)):
            return JSONResponse(result, status_code=status_code)
        if isinstance(result, bytes):
            return Response(result, status_code=status_code, media_type="application/octet-stream")
        return TextResponse(str(result), status_code=status_code)

    async def _endpoint_response(self, request: Request, route) -> Response:
        try:
            result = await invoke(route.endpoint, request, dependencies=route.dependencies)
            return self._make_response(result, route, request)
        except Exception as exc:
            return await self._error_response(request, exc)

    async def _health_response(self, request: Request) -> Response:
        """Return deployment health responses without occupying user routes."""
        method = request.method.upper()
        if method == "OPTIONS":
            return Response(status_code=204, headers={"allow": "GET, HEAD, OPTIONS"})
        if method not in {"GET", "HEAD"}:
            return JSONResponse(
                {"detail": "Method Not Allowed"},
                status_code=405,
                headers={"allow": "GET, HEAD, OPTIONS"},
            )
        if request.path == "/health/live":
            return JSONResponse({"status": "alive"})
        if not self._started:
            return JSONResponse(
                {"status": "not_ready" if request.path == "/health/ready" else "degraded"},
                status_code=503,
            )
        from ultraf.observability.health import health

        registry = self.state.get("health_registry") or health
        result = await registry.run()
        result["service"] = self.name
        if request.path == "/health/ready":
            result["status"] = "ready" if result["status"] == "ok" else "not_ready"
            status_code = 200 if result["status"] == "ready" else 503
        else:
            status_code = 200 if result["status"] == "ok" else 503
        return JSONResponse(result, status_code=status_code)

    async def handle(self, request: Request) -> Response:
        if request.path.startswith("/studio"):
            if self._studio_app is not None:
                return await self._studio_app.handle(request)
            if self._studio_spec:
                return await self._ensure_studio().handle(request)
        request.app = self
        request._trusted_proxies = self.trusted_proxies
        request.state.setdefault("request_id", request.headers.get("x-request-id") or str(uuid.uuid4()))
        request.state.setdefault("correlation_id", request.state["request_id"])
        route, params = self.router.match(request.method, request.path)
        request.route = route
        request.path_params = params if route is not None else {}

        async def final_handler(req: Request) -> Response:
            if route is None:
                allowed = (params or {}).get("allowed_methods", [])
                if req.path in {"/health", "/health/live", "/health/ready"} and not allowed:
                    return await self._health_response(req)
                if req.method.upper() == "OPTIONS" and allowed:
                    return Response(status_code=204, headers={"allow": ", ".join(allowed)})
                if allowed:
                    return JSONResponse(
                        {"detail": "Method Not Allowed"},
                        status_code=405,
                        headers={"allow": ", ".join(allowed)},
                    )
                return JSONResponse({"detail": "Not Found"}, status_code=404)
            return await self._endpoint_response(req, route)

        middlewares = list(self.middleware.middlewares)
        if route is not None:
            middlewares.extend((item, (), {}) for item in route.middleware)
        handler = MiddlewareManager.wrap_with(final_handler, middlewares)
        try:
            response = await handler(request)
            if not isinstance(response, Response):
                response = self._make_response(response, route, request)
        except Exception as exc:
            if (
                getattr(request, "_raise_server_exceptions", False)
                and not isinstance(exc, UltraFException)
            ):
                # Only genuinely unhandled exceptions propagate; framework
                # exceptions (HTTP 4xx/5xx, validation) still become responses.
                raise
            response = await self._error_response(request, exc)
        response.headers.setdefault("x-request-id", request.state["request_id"])
        if request.method.upper() == "HEAD" and response.status_code not in {204, 304}:
            response.headers["content-length"] = str(getattr(response, "_original_body_length", len(response.body)))
            response.body = b""
        return response

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    try:
                        await self.startup()
                    except Exception as exc:
                        await send({"type": "lifespan.startup.failed", "message": str(exc)})
                        return
                    await send({"type": "lifespan.startup.complete"})
                elif message["type"] == "lifespan.shutdown":
                    try:
                        await self.shutdown()
                    except Exception as exc:
                        await send({"type": "lifespan.shutdown.failed", "message": str(exc)})
                        return
                    await send({"type": "lifespan.shutdown.complete"})
                    return
            return
        if scope["type"] == "websocket":
            await self.websocket(scope, receive, send)
            return
        if scope["type"] != "http":
            return
        if str(scope.get("path", "")).startswith("/studio"):
            if self._studio_app is not None:
                await self._studio_app(scope, receive, send)
                return
            if self._studio_spec:
                await self._ensure_studio()(scope, receive, send)
                return
        # Keep direct ASGI use and ASGIAdapter on the same HTTP path.  This
        # preserves repeated headers, client metadata, disconnects, and the
        # configured request-body limit in both entry points.
        from ultraf.interfaces.asgi.adapter import handle_http

        await handle_http(self, scope, receive, send)


UltraF = Application

__all__ = ["Application", "UltraF"]
