"""WSGI response conversion."""
def response_to_wsgi(response) -> tuple[int, list[tuple[str, str]], bytes]:
    return response.status_code, list(response.headers.items()), response.body
