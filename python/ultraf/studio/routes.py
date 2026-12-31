"""HTTP route handlers for Studio."""
from ultraf.responses import JSONResponse
from ultraf.exceptions import HTTPException
from .api import collections, environments, requests as saved_requests, tests, history
from .assets import get_asset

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
    return JSONResponse({"access_token": authenticator.issue_token(user), "token_type": "bearer"})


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
    app.state.studio_store.add_history(result.to_dict())
    return JSONResponse(result.to_dict(), status_code=200 if result.error is None else 502)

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
    return JSONResponse({"name": result.name, "passed": result.passed, "error": result.error,
                         "response": result.response.to_dict() if result.response else None})

async def list_history(request):
    return JSONResponse(history.list_history(request.app.state.studio_store, int(request.query_params.get("limit", 100))))

async def openapi(request):
    from ..openapi import OpenAPIGenerator
    return JSONResponse(OpenAPIGenerator(request.app.target_app).generate())

async def update_collection(request):
    from .api import collections
    collection_id = request.path_params["collection_id"]
    data = await _json(request)
    data["id"] = collection_id
    return JSONResponse(collections.update_collection(request.app.state.studio_store, collection_id, data))

async def update_environment(request):
    from .api import environments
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
    return JSONResponse([])

async def settings(request):
    from .api.settings import get_settings
    return JSONResponse(get_settings(request.app.state.studio_config))
