"""HTTP request object used by routes and test clients."""
from collections.abc import Iterable, Mapping
from typing import Any, cast
from urllib.parse import urlsplit

from .cookies import parse_cookies
from .forms import parse_form
from .headers import Headers
from .query import QueryParams


class Request:
    # Set by the test client to propagate genuinely unhandled exceptions.
    _raise_server_exceptions: bool = False

    def __init__(self, method: str = "GET", url: str = "/", headers: Mapping | Iterable[tuple[str, str]] | None = None,
                 body: bytes | str | None = b"", query_params=None, path_params: dict | None = None,
                 client=None, state: dict | None = None) -> None:
        self.app: object = None
        self.route: object = None
        self.scope: dict = {}
        self.method = method.upper()
        self.url = url
        self.headers = headers if isinstance(headers, Headers) else Headers(headers)
        self._body = body.encode() if isinstance(body, str) else (body or b"")
        split = urlsplit(url)
        self.path = split.path or "/"
        self.query_params = query_params if query_params is not None else QueryParams(split.query)
        self.path_params = path_params or {}
        self.client = client
        self.state = state if state is not None else {}
        self.cookies = parse_cookies(self.headers.get("cookie"))

    @property
    def query(self) -> QueryParams:
        return self.query_params

    @property
    def host(self) -> str:
        return cast(str, self.headers.get("host", urlsplit(self.url).netloc or "testserver"))

    @property
    def scheme(self) -> str:
        return cast(str, self.headers.get("x-forwarded-proto", urlsplit(self.url).scheme or "http"))

    async def body(self) -> bytes:
        return self._body

    async def json(self) -> Any:
        import json
        if not self._body:
            return None
        return json.loads(self._body)

    async def text(self) -> str:
        return self._body.decode("utf-8", errors="replace")

    async def form(self) -> dict[str, str]:
        return parse_form(self._body)

    def header(self, name: str, default=None):
        return self.headers.get(name, default)
