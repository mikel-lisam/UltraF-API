#!/usr/bin/env python3
"""Verify wheel filenames and basic metadata."""
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).parents[2]

def main() -> int:
    wheels = list((ROOT / "dist").glob("*.whl"))
    if not wheels:
        print("No wheels found in dist/", file=sys.stderr)
        return 1
    for wheel in wheels:
        with zipfile.ZipFile(wheel) as archive:
            if not any(name.endswith("ultraf/_version.py") for name in archive.namelist()):
                print(f"{wheel.name} is missing ultraf/_version.py", file=sys.stderr)
                return 1
        print(f"Verified {wheel.name}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
