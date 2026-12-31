def websocket(path: str, **kwargs):
    def decorator(endpoint):
        endpoint.__ultraf_websocket__ = {"path": path, **kwargs}
        return endpoint
    return decorator
