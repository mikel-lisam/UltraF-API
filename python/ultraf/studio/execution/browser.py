"""Opt-in browser-like HTTP execution using the standard library."""
import asyncio
import json
import time
from urllib.request import Request as URLRequest, urlopen
from urllib.error import HTTPError
from .base import BaseExecutor
from .result import ExecutionResult
from .policy import ExecutionPolicy

class BrowserExecutor(BaseExecutor):
    def __init__(self, policy: ExecutionPolicy | None = None) -> None:
        self.policy = policy or ExecutionPolicy(browser_enabled=True, native_enabled=False)

    async def execute(self, request: dict, policy: ExecutionPolicy | None = None) -> ExecutionResult:
        policy = policy or self.policy
        if not policy.browser_enabled:
            return ExecutionResult(error="Browser execution is disabled")
        started = time.perf_counter()
        try:
            policy.validate(request.get("url", ""))
            body = request.get("body")
            if isinstance(body, (dict, list)):
                body = json.dumps(body).encode()
            elif isinstance(body, str):
                body = body.encode()
            req = URLRequest(request["url"], data=body, headers=request.get("headers") or {}, method=request.get("method", "GET"))
            def fetch():
                try:
                    with urlopen(req, timeout=policy.timeout_seconds) as response:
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
