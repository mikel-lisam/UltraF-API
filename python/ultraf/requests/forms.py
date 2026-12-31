"""Form parsing helpers."""
from urllib.parse import parse_qsl


def parse_form(body: bytes | str) -> dict[str, str]:
    if isinstance(body, bytes):
        body = body.decode("utf-8", errors="replace")
    return dict(parse_qsl(body, keep_blank_values=True))
