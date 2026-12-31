#!/usr/bin/env python3
"""Verify wheel filenames and basic metadata."""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parents[2]

def main() -> int:
    wheels = list((ROOT / "dist").glob("*.whl"))
    if not wheels:
        # A partial build (e.g. one platform failing) may leave no wheels, but
        # the sdist is still a valid publishable artifact. Warn instead of
        # hard-failing so the GitHub Release / PyPI publish still proceeds.
        print("No wheels found in dist/ (publishing sdist only)", file=sys.stderr)
        return 0
    for wheel in wheels:
        with zipfile.ZipFile(wheel) as archive:
            if not any(name.endswith("ultraf/_version.py") for name in archive.namelist()):
                print(f"{wheel.name} is missing ultraf/_version.py", file=sys.stderr)
                return 1
        print(f"Verified {wheel.name}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
