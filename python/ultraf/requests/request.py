"""HTTP request object used by routes and test clients."""
from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING, Any, cast
from urllib.parse import urlsplit

from .cookies import parse_cookies
from .forms import parse_form, parse_multipart
from .headers import Headers
from .query import QueryParams

if TYPE_CHECKING:
    from ultraf.security.trusted_proxies import TrustedProxies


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
        # Forwarded-header trust is configured by the application. Defaults
        # to trusting no proxies so X-Forwarded-* headers are ignored unless
        # the application explicitly declares its reverse proxies.
        self._trusted_proxies: TrustedProxies | None = None

    @property
    def client_host(self) -> str | None:
        """Return the direct peer's host, or None if unavailable."""
        if isinstance(self.client, (tuple, list)) and self.client:
            return str(self.client[0])
        if isinstance(self.client, str):
            return self.client
        return None

    def _forwarded_headers_trusted(self) -> bool:
        if self._trusted_proxies is None:
            return False
        return self._trusted_proxies.allows(self.client_host)

    @property
    def query(self) -> QueryParams:
        return self.query_params

    @property
    def host(self) -> str:
        return cast(str, self.headers.get("host", urlsplit(self.url).netloc or "testserver"))

    @property
    def scheme(self) -> str:
        # Only trust X-Forwarded-Proto when the direct peer is a configured
        # trusted proxy; otherwise a client could spoof the scheme.
        if self._forwarded_headers_trusted():
            forwarded = self.headers.get("x-forwarded-proto")
            if forwarded:
                forwarded_str: str = str(forwarded)
                return forwarded_str.split(",")[0].strip()
        return cast(str, urlsplit(self.url).scheme or "http")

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
        """Parse the request body as form data.

        Supports both ``application/x-www-form-urlencoded`` and
        ``multipart/form-data``. Multipart text parts are returned here;
        use :meth:`files` to retrieve uploaded files.
        """
        content_type = (self.headers.get("content-type") or "").lower()
        if "multipart/form-data" in content_type:
            fields, _ = parse_multipart(self._body, self.headers.get("content-type", ""))
            return fields
        return parse_form(self._body)

    async def files(self) -> dict:
        """Return uploaded files from a ``multipart/form-data`` body.

        Returns a mapping of field name to :class:`UploadFile`. Returns an
        empty dict for non-multipart requests.
        """
        content_type = (self.headers.get("content-type") or "").lower()
        if "multipart/form-data" not in content_type:
            return {}
        _, files = parse_multipart(self._body, self.headers.get("content-type", ""))
        return files

    def header(self, name: str, default=None):
        return self.headers.get(name, default)
