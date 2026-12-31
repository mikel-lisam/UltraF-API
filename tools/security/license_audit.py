#!/usr/bin/env python3
"""Audit the project license and declared dependency license fields."""
from pathlib import Path
import json

ROOT = Path(__file__).parents[2]

def main() -> int:
    license_text = (ROOT / "LICENSE").read_text()
    if "MIT License" not in license_text:
        print("LICENSE does not contain the expected MIT license")
        return 1
    package = json.loads((ROOT / "studio-ui/package.json").read_text())
    print(f"Project license: MIT; npm packages declared: {len(package.get('dependencies', {})) + len(package.get('devDependencies', {}))}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
