"""HTTP route handlers for Studio."""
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
    result = await app.state.studio_executor.execute(await _json(request))
    # Redact sensitive values before the result is stored in history or
    # returned to the client.
    payload = redact_execution_result(result.to_dict())
    app.state.studio_store.add_history(payload)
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
    return JSONResponse({"name": result.name, "passed": result.passed, "error": result.error,
                         "response": response})

async def list_history(request):
    try:
        limit = int(request.query_params.get("limit", 100))
    except (TypeError, ValueError):
        limit = 100
    return JSONResponse(history.list_history(request.app.state.studio_store, limit))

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


async def performance_run(request):
    from .performance import PerformanceRunner
    data = await _json(request)
    runner = PerformanceRunner(request.app.state.studio_executor)
    result = await runner.run(
        data.get("request", data),
        virtual_users=int(data.get("virtual_users", 10)),
        duration=float(data.get("duration", 5.0)),
        warmup=float(data.get("warmup", 0.0)),
    )
    return JSONResponse(result.to_dict())


async def export_data(request):
    store = request.app.state.studio_store
    backup = request.app.state.studio_backups
    path = backup.create("/tmp/ultraf-studio-export.json")
    import json as _json
    from pathlib import Path as _Path
    payload = {
        "format": "ultraf-studio-export",
        "version": 1,
        "collections": store.list_collections(),
        "environments": store.list_environments(),
        "requests": store.list_requests(),
        "tests": store.list_tests(),
    }
    _Path(path).write_text(_json.dumps(payload, indent=2), encoding="utf-8")
    return JSONResponse(payload)


async def import_data(request):
    data = await _json(request)
    store = request.app.state.studio_store
    created = {"collections": 0, "environments": 0, "requests": 0, "tests": 0}
    for collection in data.get("collections", []):
        store.save_collection(collection)
        created["collections"] += 1
    for environment in data.get("environments", []):
        store.save_environment(environment)
        created["environments"] += 1
    for request_def in data.get("requests", []):
        store.save_request(request_def)
        created["requests"] += 1
    for test in data.get("tests", []):
        store.save_test(test)
        created["tests"] += 1
    return JSONResponse({"imported": created}, status_code=201)


async def backup_create(request):
    backup = request.app.state.studio_backups
    path = backup.create("/tmp/ultraf-studio-backup.json")
    return JSONResponse({"created": True, "path": path})


async def backup_restore(request):
    data = await _json(request)
    backup = request.app.state.studio_backups
    store = request.app.state.studio_store
    backup.restore(data.get("path", "/tmp/ultraf-studio-backup.json"), store)
    return JSONResponse({"restored": True})
