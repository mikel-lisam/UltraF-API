def middleware(function=None, **kwargs):
    def decorator(endpoint):
        endpoint.__ultraf_middleware__ = kwargs
        return endpoint
    return decorator(function) if function else decorator
