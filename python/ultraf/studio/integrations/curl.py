"""Generate curl commands from request definitions."""
import shlex


def to_curl(request: dict) -> str:
    parts = ["curl", "-X", request.get("method", "GET"), request.get("url", "/")]
    for key, value in (request.get("headers") or {}).items():
        parts.extend(["-H", f"{key}: {value}"])
    body = request.get("body")
    if body is not None:
        if not isinstance(body, str):
            import json
            body = json.dumps(body)
        parts.extend(["--data", body])
    return " ".join(shlex.quote(str(part)) for part in parts)

from_curl = to_curl
