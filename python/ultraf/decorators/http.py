"""Standalone HTTP route decorators.

These annotate functions for routers that support metadata-based registration;
``app.get``, ``app.post``, etc. are usually more convenient.
"""
def _route(method: str, path: str, **kwargs):
    def decorator(endpoint):
        endpoint.__ultraf_route__ = {"path": path, "methods": [method], **kwargs}
        return endpoint
    return decorator

def get(path: str, **kwargs):
    return _route("GET", path, **kwargs)

def post(path: str, **kwargs):
    return _route("POST", path, **kwargs)

def put(path: str, **kwargs):
    return _route("PUT", path, **kwargs)

def patch(path: str, **kwargs):
    return _route("PATCH", path, **kwargs)

def delete(path: str, **kwargs):
    return _route("DELETE", path, **kwargs)

def options(path: str, **kwargs):
    return _route("OPTIONS", path, **kwargs)

def head(path: str, **kwargs):
    return _route("HEAD", path, **kwargs)

api_route = _route
