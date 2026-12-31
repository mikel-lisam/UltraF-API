"""Studio application factory and route registration."""
from ultraf.application import Application
from .config import StudioConfig
from .storage import StudioStore
from .execution import NativeExecutor, ExecutionPolicy
from .authentication import StudioAuthenticator
from .origin_policy import OriginPolicy
from . import routes

class StudioApplication(Application):
    def __init__(self, target_app: Application | None = None, config: StudioConfig | None = None,
                 store: StudioStore | None = None, authenticator: StudioAuthenticator | None = None,
                 **kwargs) -> None:
        self.target_app = target_app or Application(**kwargs)
        self.studio_config = config or StudioConfig()
        self.authenticator = authenticator
        self.origin_policy = OriginPolicy(self.studio_config.allowed_origins)
        self.store = store or StudioStore(self.studio_config.storage_path)
        self.executor = NativeExecutor(self.target_app, ExecutionPolicy(
            max_response_bytes=self.studio_config.max_response_bytes,
            timeout_seconds=self.studio_config.max_execution_seconds,
            browser_enabled=self.studio_config.browser_execution_enabled,
            native_enabled=self.studio_config.native_execution_enabled,
            allowed_origins=self.studio_config.allowed_origins,
        ))
        super().__init__(title="UltraF Studio", version="0.1.0", debug=False)
        self.state.studio_store = self.store
        self.state.studio_executor = self.executor
        self.state.studio_config = self.studio_config
        self.target_app.state.studio_store = self.store
        self.middleware.add(self._security_middleware)
        self._register_routes()

    async def _security_middleware(self, request, call_next):
        public_endpoints = {routes.studio_index, routes.studio_asset, routes.health, routes.token}
        route = request.route
        public_path = request.path in {"/health", "/health/live", "/health/ready"}
        public_route = route is not None and route.endpoint in public_endpoints
        if self.studio_config.authentication_required and not (public_path or public_route):
            token = (request.headers.get("authorization") or "").removeprefix("Bearer ")
            payload = self.authenticator.verify_token(token) if self.authenticator and token else None
            if payload is None:
                from ultraf.responses import JSONResponse

                return JSONResponse({"detail": "Studio authentication required"}, status_code=401)
            request.state["studio_user"] = payload
        origin = request.headers.get("origin")
        if origin:
            same_origin = origin == f"{request.scheme}://{request.host}"
            if not same_origin and not self.origin_policy.allows(origin):
                from ultraf.responses import JSONResponse

                return JSONResponse({"detail": "Origin is not allowed"}, status_code=403)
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
        self.get("/studio/settings", routes.settings)
        self.get("/studio/{asset_path:path}", routes.studio_asset)

    async def handle(self, request):
        # Route handlers need access to the Studio application state.
        request.state["studio"] = self
        # Application.handle uses request.app when handlers are invoked; attach it
        # without changing the public Request API.
        request.app = self
        return await super().handle(request)

    async def close(self) -> None:
        self.store.close()

def create_studio_app(target_app: Application | None = None, config: StudioConfig | None = None,
                      authenticator: StudioAuthenticator | None = None, **kwargs) -> StudioApplication:
    return StudioApplication(target_app=target_app, config=config, authenticator=authenticator, **kwargs)

__all__ = ["StudioApplication", "create_studio_app"]
