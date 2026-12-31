"""Studio file attachment storage."""
import uuid
from pathlib import Path


class FileStorage:
    def __init__(self, directory: str | Path = "./var/studio-files") -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def write(self, content: bytes, filename: str | None = None) -> str:
        name = f"{uuid.uuid4().hex}-{Path(filename or 'artifact').name}"
        path = self.directory / name
        path.write_bytes(content)
        return str(path)

    def read(self, name: str) -> bytes:
        path = (self.directory / Path(name).name).resolve()
        if self.directory.resolve() not in path.parents:
            raise ValueError("Invalid file path")
        return path.read_bytes()
