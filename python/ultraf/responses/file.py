"""File responses with explicit missing-file errors."""
from pathlib import Path
import mimetypes

from .response import Response


class FileResponse(Response):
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
        content = self.path.read_bytes()
        media_type = media_type or mimetypes.guess_type(self.path.name)[0] or "application/octet-stream"
        super().__init__(content, status_code=status_code, headers=headers, media_type=media_type)
        self.headers["content-disposition"] = f'attachment; filename="{self.filename}"'


__all__ = ["FileResponse"]
