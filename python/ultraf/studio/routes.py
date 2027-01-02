"""HTTP route handlers for Studio."""
from datetime import UTC
from pathlib import Path

from ultraf.exceptions import HTTPException
from ultraf.responses import JSONResponse, Response

from .api import collections, environments, history, tests
from .api import requests as saved_requests
from .assets import get_asset
from .execution.redaction import redact_execution_result


async def _json(request):
    return await request.json() or {}

async def health(request):
    return JSONResponse({"status": "ok", "service": "ultraf-studio"})


async def studio_index(request):
    return get_asset("index.html")


async def studio_asset(request):
    return get_asset(request.path_params["asset_path"])


async def token(request):
    authenticator = request.app.authenticator
    if authenticator is None:
        raise HTTPException(503, "Studio authentication is not configured")
    data = await _json(request)
    user = authenticator.authenticate(data.get("username", ""), data.get("password", ""))
    if user is None:
        raise HTTPException(401, "Invalid Studio credentials")
    response = {"access_token": authenticator.issue_token(user), "token_type": "bearer"}
    if request.app.studio_config.csrf_enabled:
        response["csrf_token"] = request.app.csrf.generate(user.id)
    return JSONResponse(response)


async def list_collections(request):
    return JSONResponse(collections.list_collections(request.app.state.studio_store))

async def create_collection(request):
    return JSONResponse(collections.create_collection(request.app.state.studio_store, await _json(request)), status_code=201)

async def get_collection(request):
    value = collections.get_collection(request.app.state.studio_store, request.path_params["collection_id"])
    if value is None:
        raise HTTPException(404, "Collection not found")
    return JSONResponse(value)

async def delete_collection(request):
    collections.delete_collection(request.app.state.studio_store, request.path_params["collection_id"])
    return JSONResponse({"deleted": True})

async def list_environments(request):
    return JSONResponse(environments.list_environments(request.app.state.studio_store))

async def create_environment(request):
    return JSONResponse(environments.create_environment(request.app.state.studio_store, await _json(request)), status_code=201)

async def get_environment(request):
    value = environments.get_environment(request.app.state.studio_store, request.path_params["environment_id"])
    if value is None:
        raise HTTPException(404, "Environment not found")
    return JSONResponse(value)

async def delete_environment(request):
    environments.delete_environment(request.app.state.studio_store, request.path_params["environment_id"])
    return JSONResponse({"deleted": True})

async def list_saved_requests(request):
    return JSONResponse(saved_requests.list_requests(request.app.state.studio_store, request.query_params.get("collection_id")))

async def save_saved_request(request):
    return JSONResponse(saved_requests.save_request(request.app.state.studio_store, await _json(request)), status_code=201)

async def delete_saved_request(request):
    saved_requests.delete_request(request.app.state.studio_store, request.path_params["request_id"])
    return JSONResponse({"deleted": True})

async def execute(request):
    app = request.app
    data = await _json(request)
    # Resolve a selected Studio environment's variables server-side so the
    # client does not have to ship secrets it never displays.
    environment_id = data.get("environment_id")
    if environment_id:
        environment = app.state.studio_store.get_environment(environment_id)
        if environment is not None:
            merged = dict(environment.get("variables") or {})
            merged.update(data.get("variables") or {})
            data["variables"] = merged
    mode = str(data.get("execution_mode") or "native").lower()
    if mode == "browser":
        from .execution.browser import BrowserExecutor

        if not app.studio_config.browser_execution_enabled:
            raise HTTPException(
                400,
                "Browser execution is disabled. Enable it with "
                "StudioConfig(browser_execution_enabled=True).",
            )
        executor = BrowserExecutor(app.state.studio_executor.policy)
    elif mode == "native":
        if not app.studio_config.native_execution_enabled:
            raise HTTPException(400, "Native execution is disabled")
        executor = app.state.studio_executor
    else:
        raise HTTPException(400, f"Unknown execution mode: {mode}")
    result = await executor.execute(data)
    # Redact sensitive values before the result is stored in history or
    # returned to the client.
    payload = redact_execution_result(result.to_dict())
    history_entry = dict(payload)
    history_entry["kind"] = "execution"
    history_entry["action"] = "execute"
    history_entry["resource"] = f"{data.get('method', 'GET')} {data.get('url', '/')}"
    history_entry["actor"] = "studio"
    app.state.studio_store.add_history(history_entry)
    return JSONResponse(payload, status_code=200 if result.error is None else 502)

async def list_tests(request):
    return JSONResponse(tests.list_tests(request.app.state.studio_store))

async def create_test(request):
    return JSONResponse(tests.save_test(request.app.state.studio_store, await _json(request)), status_code=201)

async def get_test(request):
    value = tests.get_test(request.app.state.studio_store, request.path_params["test_id"])
    if value is None:
        raise HTTPException(404, "Test not found")
    return JSONResponse(value)

async def delete_test(request):
    tests.delete_test(request.app.state.studio_store, request.path_params["test_id"])
    return JSONResponse({"deleted": True})

async def run_test(request):
    from .testing import TestRunner
    result = await tests.run_test(request.app.state.studio_store, request.path_params["test_id"], TestRunner(request.app.state.studio_executor))
    if result is None:
        raise HTTPException(404, "Test not found")
    response = result.response.to_dict() if result.response else None
    if response is not None:
        response = redact_execution_result(response)
    request.app.state.studio_store.add_test_run({
        "name": result.name,
        "passed": bool(result.passed),
        "error": result.error,
        "assertions": result.assertions,
    })
    return JSONResponse({"name": result.name, "passed": result.passed, "error": result.error,
                         "assertions": result.assertions,
                         "response": response})

async def list_history(request):
    try:
        limit = int(request.query_params.get("limit", 100))
    except (TypeError, ValueError):
        limit = 100
    return JSONResponse(history.list_history(request.app.state.studio_store, limit))

async def list_runs(request):
    try:
        limit = int(request.query_params.get("limit", 100))
    except (TypeError, ValueError):
        limit = 100
    return JSONResponse(request.app.state.studio_store.list_test_runs(limit))


async def openapi(request):
    from ..openapi import OpenAPIGenerator
    return JSONResponse(OpenAPIGenerator(request.app.target_app).generate())

async def update_collection(request):
    collection_id = request.path_params["collection_id"]
    data = await _json(request)
    data["id"] = collection_id
    return JSONResponse(collections.update_collection(request.app.state.studio_store, collection_id, data))

async def update_environment(request):
    environment_id = request.path_params["environment_id"]
    data = await _json(request)
    data["id"] = environment_id
    return JSONResponse(environments.update_environment(request.app.state.studio_store, environment_id, data))

async def update_saved_request(request):
    data = await _json(request)
    data["id"] = request.path_params["request_id"]
    return JSONResponse(saved_requests.save_request(request.app.state.studio_store, data))

async def update_test(request):
    data = await _json(request)
    data["id"] = request.path_params["test_id"]
    return JSONResponse(tests.save_test(request.app.state.studio_store, data))

async def route_list(request):
    from .api.explorer import routes as route_info
    return JSONResponse(route_info(request.app.target_app))

async def logs(request):
    buffer = request.app.state.get("studio_logs")
    return JSONResponse(buffer.list() if buffer is not None else [])


async def logs_export(request):
    """Export captured server logs as JSON or plain text.

    Developers use this to download a snapshot of recent application logs
    for debugging, sharing, or attaching to bug reports.
    """
    buffer = request.app.state.get("studio_logs")
    entries = buffer.list() if buffer is not None else []
    format = (request.query_params.get("format") or "txt").lower()
    if format == "json":
        payload = {"format": "ultraf-server-logs", "version": 1, "count": len(entries), "logs": entries}
        return JSONResponse(payload)
    # Plain-text export: one human-readable line per record.
    text = "\n".join(
        f"{entry['timestamp']} {entry['level']} {entry['message']}" for entry in entries
    )
    return Response(
        content=text,
        media_type="text/plain",
        headers={"content-disposition": "attachment; filename=\"ultraf-server-logs.txt\""},
    )

async def settings(request):
    from .api.settings import get_settings
    return JSONResponse(get_settings(request.app.state.studio_config))


async def update_settings_route(request):
    """Apply a partial settings update to the live Studio config."""
    from .api.settings import get_settings, update_settings

    app = request.app
    data = await _json(request)
    if not isinstance(data, dict):
        raise HTTPException(400, "Settings update must be an object")
    if data.get("authentication_required") is True and app.authenticator is None:
        raise HTTPException(
            400,
            "Cannot enable authentication: no Studio authenticator is configured",
        )
    try:
        update_settings(app.studio_config, data)
    except (TypeError, ValueError) as exc:
        raise HTTPException(400, str(exc)) from exc
    # Keep a live CSRF manager in sync if the signing secret changed.
    if "secret_key" in data:
        from ultraf.security.csrf import CSRFManager

        app.csrf = CSRFManager(app.studio_config.secret_key)
        app.state.studio_csrf = app.csrf
    return JSONResponse(get_settings(app.studio_config))


async def performance_run(request):
    from .performance import PerformanceRunner
    data = await _json(request)
    runner = PerformanceRunner(request.app.state.studio_executor)
    try:
        virtual_users = int(data.get("virtual_users", 10))
        duration = float(data.get("duration", 5.0))
        warmup = float(data.get("warmup", 0.0))
    except (TypeError, ValueError) as exc:
        raise HTTPException(400, "virtual_users, duration and warmup must be numbers") from exc
    result = await runner.run(
        data.get("request", data),
        virtual_users=virtual_users,
        duration=duration,
        warmup=warmup,
    )
    return JSONResponse(result.to_dict())


async def export_data(request):
    store = request.app.state.studio_store
    payload = {
        "format": "ultraf-studio-export",
        "version": 1,
        "collections": store.list_collections(),
        "environments": store.list_environments(),
        "requests": store.list_requests(),
        "tests": store.list_tests(),
    }
    return JSONResponse(payload)


async def import_data(request):
    data = await _json(request)
    if not isinstance(data, dict):
        raise HTTPException(400, "Import payload must be an object")
    store = request.app.state.studio_store
    created = {"collections": 0, "environments": 0, "requests": 0, "tests": 0}
    sections = (
        ("collections", store.save_collection),
        ("environments", store.save_environment),
        ("requests", store.save_request),
        ("tests", store.save_test),
    )
    for key, save in sections:
        items = data.get(key, [])
        if not isinstance(items, list):
            raise HTTPException(400, f"Import section {key!r} must be a list")
        for item in items:
            if not isinstance(item, dict):
                raise HTTPException(400, f"Import section {key!r} items must be objects")
            save(item)
            created[key] += 1
    return JSONResponse({"imported": created}, status_code=201)


def _backups_dir(request) -> Path:
    config = request.app.studio_config
    directory: Path = config.backups_dir()
    return directory


async def backup_create(request):
    from datetime import datetime

    backup = request.app.state.studio_backups
    stamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
    destination = _backups_dir(request) / f"ultraf-studio-backup-{stamp}.db"
    path = backup.create(destination)
    return JSONResponse({"created": True, "path": path, "name": destination.name})


async def backup_restore(request):
    data = await _json(request)
    backup = request.app.state.studio_backups
    store = request.app.state.studio_store
    backups_dir = _backups_dir(request).resolve()
    requested = str(data.get("name") or data.get("path") or "latest")
    if requested == "latest":
        candidates = sorted(backups_dir.glob("ultraf-studio-backup-*.db"))
        if not candidates:
            raise HTTPException(404, "No backup available to restore")
        source = candidates[-1]
    else:
        # Only a bare file name inside the backups directory is accepted;
        # absolute paths and traversal are refused outright.
        source = (backups_dir / Path(requested).name).resolve()
        if source.parent != backups_dir or not source.is_file():
            raise HTTPException(404, "Backup not found")
    try:
        backup.restore(source, store)
    except FileNotFoundError as exc:
        raise HTTPException(404, "Backup not found") from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return JSONResponse({"restored": True, "name": source.name})
