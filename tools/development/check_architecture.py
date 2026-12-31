#!/usr/bin/env python3
"""Check the required top-level architecture directories."""
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
REQUIRED = ["python/ultraf", "native/rust/crates", "native/c/ultraf-sys", "services/ultraf-worker", "studio-ui/src", "tests", "docs"]

def main() -> int:
    missing = [name for name in REQUIRED if not (ROOT / name).exists()]
    if missing:
        print("Missing architecture entries: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"Architecture check passed ({len(REQUIRED)} entries)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
