"""In-process native execution against an UltraF application."""
import json
import time

from ultraf.requests import Request

from .base import BaseExecutor
from .policy import ExecutionPolicy
from .result import ExecutionResult


class NativeExecutor(BaseExecutor):
    def __init__(self, app, policy: ExecutionPolicy | None = None) -> None:
        self.app = app
        self.policy = policy or ExecutionPolicy()

    async def execute(self, request: dict, policy: ExecutionPolicy | None = None) -> ExecutionResult:
        policy = policy or self.policy
        started = time.perf_counter()
        try:
            url = request.get("url", "/")
            # Relative application requests do not require network allowlisting.
            if urlsplit_scheme(url) not in {"", "http", "https"}:
                raise ValueError("Unsupported URL scheme")
            if urlsplit_scheme(url):
                policy.validate(url)
            headers = dict(request.get("headers") or {})
            body = request.get("body")
            if isinstance(body, (dict, list)):
                body = json.dumps(body).encode()
                headers.setdefault("content-type", "application/json")
            elif isinstance(body, str):
                body = body.encode()
            req = Request(request.get("method", "GET"), url, headers=headers, body=body or b"",
                          query_params=request.get("query"))
            response = await self.app.handle(req)
            if len(response.body) > policy.max_response_bytes:
                raise ValueError("Response exceeds execution limit")
            return ExecutionResult(response.status_code, dict(response.headers), response.body,
                                   (time.perf_counter() - started) * 1000,
                                   request_id=response.headers.get("x-request-id"))
        except Exception as exc:
            return ExecutionResult(status_code=500, error=str(exc), elapsed_ms=(time.perf_counter() - started) * 1000)

def urlsplit_scheme(url: str) -> str:
    from urllib.parse import urlsplit
    return urlsplit(url).scheme

NativeExecution = NativeExecutor
