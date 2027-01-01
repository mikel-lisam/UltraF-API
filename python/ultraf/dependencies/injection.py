"""Dependency declaration and recursive request-scoped resolution."""
from __future__ import annotations

import inspect
import json
from typing import Any, get_args, get_origin

from ultraf.exceptions import ValidationException
from ultraf.requests import Headers, Request, UploadFile


class Depends:
    def __init__(self, dependency=None, use_cache: bool = True) -> None:
        self.dependency = dependency
        self.use_cache = use_cache


Depend = Depends


async def maybe_await(value):
    if inspect.isawaitable(value):
        return await value
    return value


def _model_class(annotation):
    from ultraf.models import BaseModel

    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return annotation
    return None


def _convert(value, annotation, name: str):
    if annotation in (inspect.Parameter.empty, None, object):
        return value
    from ultraf.models.base import _coerce

    try:
        return _coerce(value, annotation, {}, [name])
    except (TypeError, ValueError) as exc:
        raise ValidationException([{"loc": [name], "msg": str(exc), "type": "value_error"}]) from exc


async def _body_value(request: Request, annotation, name: str):
    if annotation is bytes:
        return await request.body()
    if annotation is str:
        return await request.text()
    content_type = (request.headers.get("content-type") or "").lower()
    # UploadFile / list of UploadFile annotations always come from multipart.
    origin = get_origin(annotation)
    args = get_args(annotation)
    if annotation is UploadFile or (origin in (list, tuple, set, frozenset) and args and args[0] is UploadFile):
        files = await request.files()
        if name not in files:
            raise ValidationException([{"loc": [name], "msg": "File required", "type": "missing"}])
        value = files[name]
        return value if annotation is UploadFile else [value]
    if "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        value = await request.form()
    else:
        try:
            value = await request.json()
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValidationException([
                {"loc": ["body"], "msg": "Invalid JSON request body", "type": "json_invalid"}
            ]) from exc
    model = _model_class(annotation)
    if model is not None:
        return model.model_validate(value)
    if name in {"body", "data", "payload"} or annotation in (inspect.Parameter.empty, Any):
        return value
    return _convert(value, annotation, name)


async def _resolve_parameter(
    parameter,
    name: str,
    request: Request,
    cache: dict,
    active: set,
):
    annotation = parameter.annotation
    if name in {"request", "req"} or annotation is Request:
        return request
    if isinstance(parameter.default, Depends):
        return await resolve_dependency(
            parameter.default.dependency,
            request,
            cache,
            active,
            use_cache=parameter.default.use_cache,
        )
    if name in request.path_params:
        return _convert(request.path_params[name], annotation, name)
    if name in request.query_params:
        if get_origin(annotation) in (list, tuple, set, frozenset) and hasattr(request.query_params, "get_list"):
            value = request.query_params.get_list(name)
        else:
            value = request.query_params[name]
        return _convert(value, annotation, name)
    if name == "headers" or annotation is Headers:
        return request.headers
    if name.startswith("header_"):
        header_name = name[len("header_"):].replace("_", "-")
        value = request.headers.get(header_name)
        if value is None and parameter.default is inspect.Parameter.empty:
            raise ValidationException([{"loc": [name], "msg": "Header required", "type": "missing"}])
        return _convert(value, annotation, name) if value is not None else parameter.default
    if name in request.cookies:
        return _convert(request.cookies[name], annotation, name)
    if name in request.headers and name not in {"body", "data", "payload"}:
        return _convert(request.headers[name], annotation, name)
    # UploadFile / list of UploadFile annotations resolve from multipart files.
    origin = get_origin(annotation)
    args = get_args(annotation)
    if annotation is UploadFile or (
        origin in (list, tuple, set, frozenset) and args and args[0] is UploadFile
    ):
        files = await request.files()
        if name not in files:
            if parameter.default is not inspect.Parameter.empty:
                return parameter.default
            raise ValidationException([{"loc": [name], "msg": "File required", "type": "missing"}])
        value = files[name]
        return value if annotation is UploadFile else [value]
    body_collection = get_origin(annotation) in (list, tuple, set, frozenset, dict) or annotation in {
        list,
        tuple,
        set,
        frozenset,
        dict,
    }
    if annotation is not inspect.Parameter.empty and (
        _model_class(annotation) is not None or body_collection
    ):
        return await _body_value(request, annotation, name)
    if annotation is bytes and name in {"body", "data", "payload"}:
        return await request.body()
    if name in {"body", "data", "payload"} and (await request.body()):
        return await _body_value(request, annotation, name)
    if parameter.default is not inspect.Parameter.empty:
        return parameter.default
    raise ValidationException([{"loc": [name], "msg": "Field required", "type": "missing"}])


async def resolve_dependency(
    dependency,
    request: Request,
    cache: dict | None = None,
    active: set | None = None,
    use_cache: bool = True,
):
    if dependency is None:
        return None
    app = getattr(request, "app", None)
    overrides = getattr(app, "dependency_overrides", {}) if app is not None else {}
    dependency = overrides.get(dependency, dependency)
    cache = cache if cache is not None else {}
    active = active if active is not None else set()
    try:
        key = dependency
        hash(key)
    except TypeError:
        key = id(dependency)
    if use_cache and key in cache:
        return cache[key]
    if key in active:
        raise RuntimeError(f"Circular dependency detected for {getattr(dependency, '__name__', dependency)!r}")
    active.add(key)
    try:
        signature = inspect.signature(dependency)
        kwargs = {}
        for name, parameter in signature.parameters.items():
            if parameter.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                continue
            kwargs[name] = await _resolve_parameter(parameter, name, request, cache, active)
        if inspect.iscoroutinefunction(dependency):
            value = dependency(**kwargs)
        else:
            import asyncio

            value = await asyncio.to_thread(dependency, **kwargs)
        value = await maybe_await(value)
        if use_cache:
            cache[key] = value
        return value
    finally:
        active.discard(key)


async def invoke(endpoint, request: Request, cache: dict | None = None, dependencies=None):
    cache = cache if cache is not None else {}
    active: set = set()
    for declaration in dependencies or []:
        if isinstance(declaration, Depends):
            await resolve_dependency(
                declaration.dependency,
                request,
                cache,
                active,
                use_cache=declaration.use_cache,
            )
        else:
            await resolve_dependency(declaration, request, cache, active)
    signature = inspect.signature(endpoint)
    parameters = [parameter for parameter in signature.parameters.values()
                  if parameter.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD)]
    kwargs = {}
    try:
        for parameter in parameters:
            kwargs[parameter.name] = await _resolve_parameter(
                parameter,
                parameter.name,
                request,
                cache,
                active,
            )
        if inspect.iscoroutinefunction(endpoint):
            result = endpoint(**kwargs)
        else:
            import asyncio

            result = await asyncio.to_thread(endpoint, **kwargs)
        return await maybe_await(result)
    finally:
        active.clear()


__all__ = ["Depends", "Depend", "maybe_await", "resolve_dependency", "invoke"]
