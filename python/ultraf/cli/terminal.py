"""Terminal formatting helpers."""
import shutil


def width() -> int:
    return shutil.get_terminal_size((80, 20)).columns

def heading(text: str) -> str:
    return f"\n{text}\n{'=' * len(text)}"

def color(text: str, code: str = "36") -> str:
    return f"\033[{code}m{text}\033[0m"
