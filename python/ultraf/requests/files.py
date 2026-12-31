"""Uploaded file value object."""
from dataclasses import dataclass
from typing import BinaryIO


@dataclass
class UploadFile:
    filename: str
    file: BinaryIO
    content_type: str | None = None
    size: int | None = None

    async def read(self) -> bytes:
        return self.file.read()

    async def close(self) -> None:
        self.file.close()
