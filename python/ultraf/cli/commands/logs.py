"""Read application logs."""
from pathlib import Path

def run(path: str = "logs/ultraf.log", lines: int = 100) -> None:
    file = Path(path)
    if not file.exists():
        print(f"Log file does not exist: {file}")
        return
    print("".join(file.read_text().splitlines(keepends=True)[-lines:]), end="")
