"""Request context helpers."""
from contextvars import ContextVar
from typing import Any

from ultraf.requests.request import Request

request_context: ContextVar[Request | None] = ContextVar("ultraf_request", default=None)
# ContextVar defaults must not be mutable; callers treat ``None`` as empty.
state_context: ContextVar[dict[str, Any] | None] = ContextVar("ultraf_state", default=None)

class RequestContext:
    def __init__(self, request: Request) -> None:
        self.request = request

    def __enter__(self):
        self._token = request_context.set(self.request)
        return self

    def __exit__(self, *exc_info) -> None:
        request_context.reset(self._token)
