"""WSGI response conversion."""
from collections.abc import AsyncIterable


def response_to_wsgi(response) -> tuple[int, list[tuple[str, str]], bytes]:
    """Convert a response to (status, headers, body) for WSGI.

    Synchronous streaming bodies are joined into one bytes payload (the
    adapter collects everything before returning anyway).  Async streaming
    bodies must be collected by the adapter's event loop first; see
    :meth:`WSGIAdapter.__call__`.
    """
    headers = list(response.headers.items())
    iterator = getattr(response, "body_iterator", None)
    if iterator is not None and not isinstance(iterator, AsyncIterable):
        content = b"".join(
            chunk if isinstance(chunk, bytes) else str(chunk).encode()
            for chunk in iterator
        )
        return response.status_code, headers, content
    return response.status_code, headers, response.body
