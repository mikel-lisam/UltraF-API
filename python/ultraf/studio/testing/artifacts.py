"""Test artifact serialization."""
import json
from pathlib import Path


class TestArtifacts:
    def __init__(self, directory: str | Path = "./var/studio-test-artifacts") -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def write_report(self, report: dict, name: str = "report.json") -> str:
        path = self.directory / Path(name).name
        path.write_text(json.dumps(report, indent=2))
        return str(path)

    def write_attachment(self, content: bytes, name: str) -> str:
        path = self.directory / Path(name).name
        path.write_bytes(content)
        return str(path)
