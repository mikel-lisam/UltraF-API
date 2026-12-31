"""Terminal output helpers."""
import json
import sys


def print_json(value) -> None:
    print(json.dumps(value, indent=2, ensure_ascii=False))

def print_error(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)

def success(message: str) -> None:
    print(f"✓ {message}")
