"""File responses with safe path handling left to the caller."""
from pathlib import Path
import mimetypes
from .response import Response

class FileResponse(Response):
    def __init__(self, path: str | Path, status_code: int = 200, headers=None,
                 media_type: str | None = None, filename: str | None = None) -> None:
        self.path = Path(path)
        self.filename = filename or self.path.name
        content = self.path.read_bytes() if self.path.exists() else b""
        media_type = media_type or mimetypes.guess_type(self.path.name)[0] or "application/octet-stream"
        super().__init__(content, status_code=status_code, headers=headers, media_type=media_type)
        self.headers["content-disposition"] = f'attachment; filename="{self.filename}"'
