"""Studio application factory and route registration."""
import logging
import os

from ultraf._version import __version__ as _package_version
from ultraf.application import Application
from ultraf.responses import JSONResponse, Response
from ultraf.security.csrf import CSRFManager

from . import routes
from .authentication import StudioAuthenticator
from .config import StudioConfig
from .execution import ExecutionPolicy, NativeExecutor
from .logs import LogBuffer
from .origin_policy import OriginPolicy
from .storage import StudioBackups, StudioStore

_STATE_CHANGING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


class StudioApplication(Application):
    def __init__(self, target_app: Application | None = None, config: StudioConfig | None = None,
                 store: StudioStore | None = None, authenticator: StudioAuthenticator | None = None,
                 **kwargs) -> None:
        self.target_app = target_app or Application(**kwargs)
        self.studio_config = config or StudioConfig()
        self.authenticator = authenticator
        if self.studio_config.authentication_required and self.authenticator is None:
            # Build an authenticator from the environment so the documented
            # production path works, otherwise fail fast instead of serving
            # a Studio whose login endpoint can never succeed.
            username = os.environ.get("ULTRAF_STUDIO_USERNAME", "")
            password = os.environ.get("ULTRAF_STUDIO_PASSWORD", "")
            if username and password:
                self.authenticator = StudioAuthenticator(
                    {username: password},
                    signing_secret=os.environ.get(
                        "ULTRAF_STUDIO_SECRET_KEY", self.studio_config.secret_key
                    ),
                )
            else:
                raise ValueError(
                    "Studio authentication is required but no authenticator is "
                    "configured. Pass authenticator=StudioAuthenticator({...}) "
                    "to create_studio_app(), set ULTRAF_STUDIO_USERNAME and "
                    "ULTRAF_STUDIO_PASSWORD, or set "
                    "StudioConfig(authentication_required=False) for local "
                    "development only."
                )
        self.origin_policy = OriginPolicy(
            self.studio_config.allowed_origins,
            self.studio_config.allowed_origin_patterns,
        )
        self.store = store or StudioStore(
            self.studio_config.storage_path,
            max_history=self.studio_config.max_history,
        )
        self.csrf = CSRFManager(self.studio_config.secret_key)
        self.executor = NativeExecutor(self.target_app, ExecutionPolicy(
            max_response_bytes=self.studio_config.max_response_bytes,
            timeout_seconds=self.studio_config.max_execution_seconds,
            browser_enabled=self.studio_config.browser_execution_enabled,
            native_enabled=self.studio_config.native_execution_enabled,
            allowed_origins=self.studio_config.allowed_origins,
        ))
        super().__init__(title="UltraF Studio", version=_package_version, debug=False)
        # This application *is* the Studio: disable self-delegation so
        # /studio paths route here instead of mounting a nested Studio.
        self._studio_spec = None
        self._studio_app = None
        self.studio = None
        # Point the wrapped application at this Studio so embedded mounts
        # (Application(studio=True), create_studio_app(app), ...) delegate.
        if hasattr(self.target_app, "_studio_app"):
            self.target_app._studio_app = self
        # Capture framework log records for the Studio logs view.  Attach to
        # both the UltraF framework logger and Uvicorn's access logger so the
        # exported logs include request/response records from a running server.
        self.log_buffer = LogBuffer()
        self.log_buffer.setLevel(logging.INFO)
        self._log_buffer_loggers = ("ultraf", "uvicorn", "uvicorn.access", "uvicorn.error")
        for name in self._log_buffer_loggers:
            logging.getLogger(name).addHandler(self.log_buffer)
        # Uvicorn calls logging.config.dictConfig() when the server starts,
        # which replaces handlers and would detach the buffer.  Re-attach in
        # the lifespan startup hook, which runs after Uvicorn configures
        # logging so records are captured for the logs view and export.
        self.lifespan.on_startup(self._reattach_log_buffer)
        self.state.studio_store = self.store
        self.state.studio_executor = self.executor
        self.state.studio_config = self.studio_config
        self.state.studio_csrf = self.csrf
        self.state.studio_logs = self.log_buffer
        self.state.studio_backups = StudioBackups(self.store)
        self.target_app.state.studio_store = self.store
        self.middleware.add(self._security_middleware)
        self._register_routes()

    def _reattach_log_buffer(self) -> None:
        """Re-attach the log buffer after Uvicorn reconfigures logging."""
        for name in self._log_buffer_loggers:
            logging.getLogger(name).addHandler(self.log_buffer)

    async def _security_middleware(self, request, call_next):
        public_endpoints = {routes.studio_index, routes.studio_asset, routes.health, routes.token}
        route = request.route
        public_path = request.path in {"/health", "/health/live", "/health/ready"}
        public_route = route is not None and route.endpoint in public_endpoints
        if self.studio_config.authentication_required and not (public_path or public_route):
            token = (request.headers.get("authorization") or "").removeprefix("Bearer ")
            payload = self.authenticator.verify_token(token) if self.authenticator and token else None
            if payload is None:
                return JSONResponse({"detail": "Studio authentication required"}, status_code=401)
            request.state["studio_user"] = payload
        origin = request.headers.get("origin")
        if origin:
            same_origin = origin == f"{request.scheme}://{request.host}"
            if not same_origin and not self.origin_policy.allows(origin):
                return JSONResponse({"detail": "Origin is not allowed"}, status_code=403)
        # CSRF protection guards state-changing routes while an authenticated
        # session exists.  The double-submit token is signed with the Studio
        # secret and bound to the authenticated session id.
        if (
            self.studio_config.csrf_enabled
            and self.studio_config.authentication_required
            and not (public_path or public_route)
            and request.method.upper() in _STATE_CHANGING_METHODS
        ):
            session_id = str(request.state.get("studio_user", {}).get("sub", ""))
            provided = request.headers.get("x-csrf-token") or ""
            if not session_id or not self.csrf.validate(session_id, provided):
                return JSONResponse({"detail": "CSRF token invalid or missing"}, status_code=403)
        return await call_next(request)

    def _register_routes(self) -> None:
        self.get("/studio", routes.studio_index)
        self.get("/studio/", routes.studio_index)
        self.get("/studio/health", routes.health)
        self.post("/studio/auth/token", routes.token)
        self.get("/studio/collections", routes.list_collections)
        self.post("/studio/collections", routes.create_collection)
        self.get("/studio/collections/{collection_id}", routes.get_collection)
        self.put("/studio/collections/{collection_id}", routes.update_collection)
        self.delete("/studio/collections/{collection_id}", routes.delete_collection)
        self.get("/studio/environments", routes.list_environments)
        self.post("/studio/environments", routes.create_environment)
        self.get("/studio/environments/{environment_id}", routes.get_environment)
        self.put("/studio/environments/{environment_id}", routes.update_environment)
        self.delete("/studio/environments/{environment_id}", routes.delete_environment)
        self.get("/studio/requests", routes.list_saved_requests)
        self.post("/studio/requests", routes.save_saved_request)
        self.put("/studio/requests/{request_id}", routes.update_saved_request)
        self.delete("/studio/requests/{request_id}", routes.delete_saved_request)
        self.post("/studio/execute", routes.execute)
        self.get("/studio/tests", routes.list_tests)
        self.post("/studio/tests", routes.create_test)
        self.get("/studio/tests/{test_id}", routes.get_test)
        self.put("/studio/tests/{test_id}", routes.update_test)
        self.delete("/studio/tests/{test_id}", routes.delete_test)
        self.post("/studio/tests/{test_id}/run", routes.run_test)
        self.get("/studio/history", routes.list_history)
        self.get("/studio/openapi.json", routes.openapi)
        self.get("/studio/routes", routes.route_list)
        self.get("/studio/logs", routes.logs)
        self.get("/studio/logs/export", routes.logs_export)
        self.get("/studio/settings", routes.settings)
        self.put("/studio/settings", routes.update_settings_route)
        self.get("/studio/runs", routes.list_runs)
        self.post("/studio/performance", routes.performance_run)
        self.get("/studio/export", routes.export_data)
        self.post("/studio/import", routes.import_data)
        self.post("/studio/backups", routes.backup_create)
        self.post("/studio/backups/restore", routes.backup_restore)
        self.get("/studio/{asset_path:path}", routes.studio_asset)

    async def handle(self, request) -> Response:
        # Route handlers need access to the Studio application state.
        request.state["studio"] = self
        # Application.handle uses request.app when handlers are invoked; attach it
        # without changing the public Request API.
        request.app = self
        # Any path that is not part of the Studio API (and not a health probe) is
        # proxied to the wrapped target application so the underlying app's own
        # routes keep working alongside Studio instead of returning 404.
        path = request.path
        if (
            self.target_app is not None
            and not path.startswith("/studio")
            and path not in {"/health", "/health/live", "/health/ready"}
        ):
            request.app = self.target_app
            return await self.target_app.handle(request)
        return await super().handle(request)

    async def close(self) -> None:
        for name in self._log_buffer_loggers:
            logging.getLogger(name).removeHandler(self.log_buffer)
        self.store.close()


def create_studio_app(target_app: Application | None = None, config: StudioConfig | None = None,
                      authenticator: StudioAuthenticator | None = None, **kwargs) -> StudioApplication:
    return StudioApplication(target_app=target_app, config=config, authenticator=authenticator, **kwargs)


__all__ = ["StudioApplication", "create_studio_app"]
