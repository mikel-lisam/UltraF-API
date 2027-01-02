"""In-process native execution against an UltraF application."""
from __future__ import annotations

import asyncio
import base64
import json
import re
import time
from collections.abc import AsyncIterable, Iterable
from urllib.parse import urlsplit

from ultraf.requests import Request
from ultraf.responses import Response

from .base import BaseExecutor
from .policy import ExecutionPolicy
from .result import ExecutionResult

_VARIABLE_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
_PATH_PARAM_RE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)(?::[A-Za-z]+)?\}")


def interpolate(value, variables: dict):
    """Replace ``{{name}}`` placeholders in strings nested in dict/list."""
    if isinstance(value, str):
        return _VARIABLE_RE.sub(
            lambda m: str(variables.get(m.group(1), m.group(0))), value
        )
    if isinstance(value, dict):
        return {k: interpolate(v, variables) for k, v in value.items()}
    if isinstance(value, list):
        return [interpolate(v, variables) for v in value]
    return value


def substitute_path_parameters(url: str, parameters: dict) -> str:
    """Replace ``{name}`` / ``{name:converter}`` placeholders in a URL path."""
    if not parameters:
        return url
    parts = urlsplit(url)
    path = _PATH_PARAM_RE.sub(
        lambda m: str(parameters.get(m.group(1), m.group(0))), parts.path
    )
    rebuilt = path
    if parts.netloc:
        rebuilt = f"{parts.scheme}://{parts.netloc}{path}"
    if parts.query:
        rebuilt += f"?{parts.query}"
    return rebuilt


def apply_authentication(headers: dict, authentication: dict | None) -> dict:
    """Apply an AuthEditor-style authentication block to request headers."""
    if not authentication or not isinstance(authentication, dict):
        return headers
    kind = authentication.get("type")
    if kind == "bearer" and authentication.get("token"):
        headers.setdefault("authorization", f"Bearer {authentication['token']}")
    elif kind == "basic" and authentication.get("username") is not None:
        raw = f"{authentication.get('username', '')}:{authentication.get('password', '')}"
        headers.setdefault(
            "authorization", "Basic " + base64.b64encode(raw.encode()).decode()
        )
    elif kind == "apiKey" and authentication.get("key"):
        headers.setdefault(str(authentication["key"]), str(authentication.get("value", "")))
    return headers


async def collect_body(response: Response, limit: int) -> bytes:
    """Materialize a (possibly streaming) response body up to ``limit``."""
    iterator = getattr(response, "body_iterator", None)
    if iterator is None:
        return response.body
    chunks: list[bytes] = []
    total = 0

    async def _add(chunk) -> None:
        nonlocal total
        data = chunk if isinstance(chunk, bytes) else str(chunk).encode()
        total += len(data)
        if total > limit:
            raise ValueError("Response exceeds execution limit")
        chunks.append(data)

    if isinstance(iterator, AsyncIterable):
        async for chunk in iterator:
            await _add(chunk)
    elif isinstance(iterator, Iterable):
        for chunk in iterator:
            await _add(chunk)
    return b"".join(chunks)


def urlsplit_scheme(url: str) -> str:
    return urlsplit(url).scheme


class NativeExecutor(BaseExecutor):
    def __init__(self, app, policy: ExecutionPolicy | None = None) -> None:
        self.app = app
        self.policy = policy or ExecutionPolicy()

    async def execute(self, request: dict, policy: ExecutionPolicy | None = None) -> ExecutionResult:
        policy = policy or self.policy
        started = time.perf_counter()
        try:
            if not policy.native_enabled:
                return ExecutionResult(
                    status_code=403,
                    error="Native execution is disabled",
                    elapsed_ms=(time.perf_counter() - started) * 1000,
                )
            variables = request.get("variables") or {}
            url = interpolate(request.get("url", "/"), variables)
            url = substitute_path_parameters(
                url, request.get("pathParameters") or request.get("path_parameters") or {}
            )
            # Relative application requests do not require network allowlisting.
            scheme = urlsplit_scheme(url)
            if scheme not in {"", "http", "https"}:
                raise ValueError("Unsupported URL scheme")
            if scheme or urlsplit(url).netloc:
                policy.validate(url)
            headers = dict(interpolate(request.get("headers") or {}, variables))
            headers = apply_authentication(
                headers, interpolate(request.get("authentication"), variables)
            )
            body = interpolate(request.get("body"), variables)
            if isinstance(body, (dict, list)):
                body = json.dumps(body).encode()
                headers.setdefault("content-type", "application/json")
            elif isinstance(body, str):
                body = body.encode()
            req = Request(request.get("method", "GET"), url, headers=headers, body=body or b"",
                          query_params=request.get("query"))
            timeout = policy.timeout_seconds
            if timeout and timeout > 0:
                response = await asyncio.wait_for(self.app.handle(req), timeout=timeout)
            else:
                response = await self.app.handle(req)
            raw_body = await collect_body(response, policy.max_response_bytes)
            return ExecutionResult(response.status_code, dict(response.headers), raw_body,
                                   (time.perf_counter() - started) * 1000,
                                   request_id=response.headers.get("x-request-id"))
        except TimeoutError:
            return ExecutionResult(
                status_code=504,
                error=f"Execution timed out after {policy.timeout_seconds}s",
                elapsed_ms=(time.perf_counter() - started) * 1000,
            )
        except Exception as exc:
            return ExecutionResult(status_code=500, error=str(exc), elapsed_ms=(time.perf_counter() - started) * 1000)


NativeExecution = NativeExecutor
