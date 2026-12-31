#!/usr/bin/env python3
"""Check that the top-level public API can be imported."""
from pathlib import Path
import sys

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "python"))

def main() -> int:
    import ultraf
    missing = [name for name in ultraf.__all__ if not hasattr(ultraf, name)]
    if missing:
        print("Missing public exports: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"Public API check passed ({len(ultraf.__all__)} exports)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
