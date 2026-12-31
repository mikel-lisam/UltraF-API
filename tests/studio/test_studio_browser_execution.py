import asyncio
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ultraf.studio.execution import BrowserExecutor, ExecutionPolicy


def test_browser_execution_disabled_by_default():
    result = asyncio.run(
        BrowserExecutor(ExecutionPolicy(browser_enabled=False)).execute(
            {"url": "https://example.com"}
        )
    )
    assert result.error == "Browser execution is disabled"


class _Handler(BaseHTTPRequestHandler):
    """Serves /ok and redirects /redirect to a configured host."""

    def do_GET(self):  # noqa: N802 - http.server naming
        if self.path == "/ok":
            self._send(200, b'{"ok": true}', "application/json")
        elif self.path == "/redirect":
            self._send(302, b"", location=self.server.redirect_target)
        else:
            self._send(404, b"missing", "text/plain")

    def _send(self, status, body, content_type="text/plain", location=None):
        self.send_response(status)
        self.send_header("content-type", content_type)
        if location:
            self.send_header("location", location)
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # silence test output
        pass


def _serve(redirect_target):
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    server.redirect_target = redirect_target
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_browser_redirect_allowlist_blocks_arbitrary_hosts():
    evil = _serve("")  # target host, serves nothing useful
    evil_port = evil.server_address[1]
    # ``localhost`` resolves to loopback but is a different hostname, so the
    # allowlist entry for 127.0.0.1 must not cover it.
    source = _serve(f"http://localhost:{evil_port}/secret")
    port = source.server_address[1]
    policy = ExecutionPolicy(
        browser_enabled=True,
        allowed_hosts=["127.0.0.1"],
    )
    executor = BrowserExecutor(policy)
    result = asyncio.run(
        executor.execute({"url": f"http://127.0.0.1:{port}/redirect"})
    )
    source.shutdown()
    evil.shutdown()
    # The redirect was refused (not followed): the raw 302 is returned and
    # the cross-host target body must never load.
    assert result.status_code == 302
    assert b"secret" not in result.body



def test_browser_redirect_allowlist_allows_matching_hosts():
    source = _serve("http://127.0.0.1:1")  # same-host redirect that fails
    port = source.server_address[1]
    # A redirect to the same allowlisted host must be followed.
    source.redirect_target = f"http://127.0.0.1:{port}/ok"
    policy = ExecutionPolicy(
        browser_enabled=True,
        allowed_hosts=["127.0.0.1"],
    )
    executor = BrowserExecutor(policy)
    result = asyncio.run(
        executor.execute({"url": f"http://127.0.0.1:{port}/redirect"})
    )
    source.shutdown()
    assert result.ok is True
    assert b"ok" in result.body
