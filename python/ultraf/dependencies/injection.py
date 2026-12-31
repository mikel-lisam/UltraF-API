"""Dependency declaration and recursive resolution."""
import inspect
from ultraf.requests import Request

class Depends:
    def __init__(self, dependency=None, use_cache: bool = True) -> None:
        self.dependency = dependency
        self.use_cache = use_cache

Depend = Depends

async def maybe_await(value):
    if inspect.isawaitable(value):
        return await value
    return value

async def resolve_dependency(dependency, request: Request, cache: dict | None = None):
    cache = cache if cache is not None else {}
    if dependency is None:
        return None
    key = getattr(dependency, "__name__", dependency)
    if key in cache:
        return cache[key]
    signature = inspect.signature(dependency)
    kwargs = {}
    for name, parameter in signature.parameters.items():
        if name == "request" or parameter.annotation is Request:
            kwargs[name] = request
            continue
        if name in request.path_params:
            kwargs[name] = request.path_params[name]
            continue
        if isinstance(parameter.default, Depends):
            nested = parameter.default.dependency
            kwargs[name] = await resolve_dependency(nested, request, cache)
            continue
        if name in request.query_params:
            kwargs[name] = request.query_params[name]
            continue
        if parameter.default is inspect.Parameter.empty:
            raise TypeError(f"Cannot resolve dependency parameter {name!r}")
    value = await maybe_await(dependency(**kwargs))
    cache[key] = value
    return value

async def invoke(endpoint, request: Request, cache: dict | None = None):
    cache = cache if cache is not None else {}
    signature = inspect.signature(endpoint)
    kwargs = {}
    for name, parameter in signature.parameters.items():
        if name == "request" or parameter.annotation is Request:
            kwargs[name] = request
        elif name in request.path_params:
            kwargs[name] = request.path_params[name]
        elif isinstance(parameter.default, Depends):
            kwargs[name] = await resolve_dependency(parameter.default.dependency, request, cache)
        elif name in request.query_params:
            kwargs[name] = request.query_params[name]
        elif parameter.default is not inspect.Parameter.empty:
            continue
        elif len(signature.parameters) == 1:
            kwargs[name] = request
        else:
            raise TypeError(f"Cannot resolve endpoint parameter {name!r}")
    return await maybe_await(endpoint(**kwargs))
