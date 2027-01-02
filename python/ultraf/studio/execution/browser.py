"""Opt-in browser-like HTTP execution using the standard library."""
import asyncio
import json
import time
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
from urllib.request import Request as URLRequest

from .base import BaseExecutor
from .native import apply_authentication, interpolate, substitute_path_parameters
from .policy import ExecutionPolicy
from .result import ExecutionResult


class _RevalidatingRedirectHandler(HTTPRedirectHandler):
    """Follow redirects only when the destination is still allowlisted."""

    def __init__(self, policy) -> None:
        self.policy = policy

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        absolute = urljoin(req.full_url, newurl)
        if not self.policy.allowlist().allows(absolute):
            # Refusing the hop raises HTTPError, which the caller turns into
            # an execution error instead of following the redirect.
            return None
        return super().redirect_request(req, fp, code, msg, headers, absolute)


class BrowserExecutor(BaseExecutor):
    def __init__(self, policy: ExecutionPolicy | None = None) -> None:
        self.policy = policy or ExecutionPolicy(browser_enabled=True, native_enabled=False)

    async def execute(self, request: dict, policy: ExecutionPolicy | None = None) -> ExecutionResult:
        policy = policy or self.policy
        if not policy.browser_enabled:
            return ExecutionResult(error="Browser execution is disabled")
        started = time.perf_counter()
        try:
            variables = request.get("variables") or {}
            url = substitute_path_parameters(
                str(interpolate(request.get("url", ""), variables)),
                request.get("pathParameters") or request.get("path_parameters") or {},
            )
            if not urlsplit(url).netloc:
                return ExecutionResult(
                    error="Browser execution requires an absolute URL",
                    elapsed_ms=(time.perf_counter() - started) * 1000,
                )
            policy.validate(url)
            body = interpolate(request.get("body"), variables)
            if isinstance(body, (dict, list)):
                body = json.dumps(body).encode()
            elif isinstance(body, str):
                body = body.encode()
            headers = apply_authentication(
                dict(interpolate(request.get("headers") or {}, variables)),
                interpolate(request.get("authentication"), variables),
            )
            req = URLRequest(url, data=body, headers=headers,
                             method=request.get("method", "GET"))
            opener = build_opener(_RevalidatingRedirectHandler(policy))

            def fetch():
                try:
                    with opener.open(req, timeout=policy.timeout_seconds) as response:
                        return response.status, dict(response.headers), response.read(policy.max_response_bytes + 1)
                except HTTPError as exc:
                    return exc.code, dict(exc.headers), exc.read(policy.max_response_bytes + 1)

            status, headers, content = await asyncio.to_thread(fetch)
            if len(content) > policy.max_response_bytes:
                raise ValueError("Response exceeds execution limit")
            return ExecutionResult(status, headers, content, (time.perf_counter() - started) * 1000)
        except Exception as exc:
            return ExecutionResult(error=str(exc), elapsed_ms=(time.perf_counter() - started) * 1000)


BrowserExecution = BrowserExecutor
