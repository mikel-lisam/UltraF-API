"""File responses with explicit missing-file errors.

Files are streamed from disk in chunks instead of being read into memory,
so large downloads do not exhaust RAM.  ``Content-Length`` is still set
from the file size.
"""
import mimetypes
from collections.abc import Iterator
from pathlib import Path

from .streaming import StreamingResponse

_CHUNK_SIZE = 64 * 1024


class FileResponse(StreamingResponse):
    def __init__(
        self,
        path: str | Path,
        status_code: int = 200,
        headers=None,
        media_type: str | None = None,
        filename: str | None = None,
    ) -> None:
        self.path = Path(path)
        if not self.path.is_file():
            from ultraf.exceptions import HTTPException

            raise HTTPException(404, "File not found")
        self.filename = filename or self.path.name
        media_type = media_type or mimetypes.guess_type(self.path.name)[0] or "application/octet-stream"
        super().__init__(self._iter_file(), status_code=status_code, headers=headers, media_type=media_type)
        self.headers["content-disposition"] = f'attachment; filename="{self.filename}"'
        self.headers["content-length"] = str(self.path.stat().st_size)

    def _iter_file(self) -> Iterator[bytes]:
        with self.path.open("rb") as handle:
            while True:
                chunk = handle.read(_CHUNK_SIZE)
                if not chunk:
                    break
                yield chunk


__all__ = ["FileResponse"]
