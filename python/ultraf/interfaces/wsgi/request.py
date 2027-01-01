"""WSGI environ to request conversion."""
from ultraf.requests import Request


def request_from_environ(environ: dict, body: bytes = b"") -> Request:
    headers = {}
    for key, value in environ.items():
        if key.startswith("HTTP_"):
            headers[key[5:].replace("_", "-").lower()] = value
    if environ.get("CONTENT_TYPE"):
        headers["content-type"] = environ["CONTENT_TYPE"]
    path = environ.get("PATH_INFO", "/")
    query = environ.get("QUERY_STRING", "")
    client = environ.get("REMOTE_ADDR")
    return Request(environ.get("REQUEST_METHOD", "GET"), path + (("?" + query) if query else ""), headers=headers, body=body, client=client)
