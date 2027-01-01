"""Form and multipart parsing helpers.

Supports both ``application/x-www-form-urlencoded`` and
``multipart/form-data`` request bodies. Multipart parsing is implemented
in pure Python so the framework has no hard dependency on a multipart
library and works identically across the ASGI and WSGI adapters.
"""
from __future__ import annotations

import re
from urllib.parse import parse_qsl

from .files import UploadFile

__all__ = ["parse_form", "parse_multipart", "MultipartParseError"]


class MultipartParseError(ValueError):
    """Raised when a multipart body cannot be parsed."""


def parse_form(body: bytes | str) -> dict[str, str]:
    """Parse an ``application/x-www-form-urlencoded`` body."""
    if isinstance(body, bytes):
        body = body.decode("utf-8", errors="replace")
    return dict(parse_qsl(body, keep_blank_values=True))


def _parse_content_disposition(value: str) -> dict[str, str]:
    """Extract ``name`` and ``filename`` from a Content-Disposition header."""
    fields: dict[str, str] = {}
    for match in re.finditer(r'([a-zA-Z0-9_]+)\s*=\s*"([^"]*)"', value):
        fields[match.group(1).lower()] = match.group(2)
    # Also accept unquoted values (some clients omit quotes).
    for match in re.finditer(r'([a-zA-Z0-9_]+)\s*=\s*([^;]+)', value):
        key = match.group(1).lower()
        if key not in fields:
            fields[key] = match.group(2).strip()
    return fields


def parse_multipart(body: bytes, content_type: str) -> tuple[dict[str, str], dict[str, UploadFile]]:
    """Parse a ``multipart/form-data`` body.

    Returns ``(fields, files)`` where ``fields`` holds text values and
    ``files`` holds :class:`UploadFile` objects for file parts.
    """
    match = re.search(r'boundary="?([^";]+)"?', content_type or "")
    if not match:
        raise MultipartParseError("Multipart body is missing a boundary parameter")
    boundary = match.group(1).encode("utf-8")

    delimiter = b"--" + boundary
    fields: dict[str, str] = {}
    files: dict[str, UploadFile] = {}

    # Split on the delimiter. The final part is the closing "--".
    segments = body.split(delimiter)
    for segment in segments:
        # A trailing segment is the closing delimiter or whitespace.
        if segment in (b"", b"--", b"--\r\n", b"\r\n"):
            continue
        # Strip a single leading CRLF left by the delimiter.
        if segment.startswith(b"\r\n"):
            segment = segment[2:]
        elif segment.startswith(b"\n"):
            segment = segment[1:]
        # Strip a trailing CRLF before the next delimiter.
        if segment.endswith(b"\r\n"):
            segment = segment[:-2]
        elif segment.endswith(b"\n"):
            segment = segment[:-1]
        if not segment:
            continue

        # Split headers from the body.
        sep = segment.find(b"\r\n\r\n")
        if sep == -1:
            sep = segment.find(b"\n\n")
            if sep == -1:
                continue
            header_block, payload = segment[:sep], segment[sep + 2:]
        else:
            header_block, payload = segment[:sep], segment[sep + 4:]

        header_text = header_block.decode("utf-8", errors="replace")
        header_lines = header_text.splitlines()
        disposition = ""
        part_content_type = None
        for line in header_lines:
            if line.lower().startswith("content-disposition:"):
                disposition = line.split(":", 1)[1].strip()
            elif line.lower().startswith("content-type:"):
                part_content_type = line.split(":", 1)[1].strip()

        meta = _parse_content_disposition(disposition)
        name = meta.get("name")
        if not name:
            continue

        filename = meta.get("filename")
        if filename is not None:
            # A file part. Wrap the payload bytes in an in-memory file object.
            from io import BytesIO

            files[name] = UploadFile(
                filename=filename,
                file=BytesIO(payload),
                content_type=part_content_type,
                size=len(payload),
            )
        else:
            fields[name] = payload.decode("utf-8", errors="replace")

    return fields, files
