"""Generate client snippets for common languages."""
import json


def generate_python(request: dict) -> str:
    body = request.get("body")
    return (f"import requests\n\nresponse = requests.request({request.get('method', 'GET')!r}, {request.get('url', '/')!r}, "
            f"headers={request.get('headers', {})!r}, json={body!r})\nprint(response.status_code, response.text)\n")

def generate_javascript(request: dict) -> str:
    body = request.get("body")
    return (f"const response = await fetch({request.get('url', '/')!r}, {{\n"
            f"  method: {request.get('method', 'GET')!r},\n  headers: {json.dumps(request.get('headers', {}))},\n"
            f"  body: {json.dumps(body) if body is not None else 'undefined'}\n}});\n"
            "console.log(response.status, await response.text());\n")

def generate_curl(request: dict) -> str:
    from .curl import to_curl
    return to_curl(request)
