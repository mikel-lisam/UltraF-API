#!/usr/bin/env python3
"""Verify consistency of the Python package version."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]

def main() -> int:
    version_text = (ROOT / "python/ultraf/_version.py").read_text()
    version = re.search(r'__version__\s*=\s*["\']([^"\']+)', version_text).group(1)
    pyproject = (ROOT / "pyproject.toml").read_text()
    if f'version = "{version}"' not in pyproject:
        print("pyproject.toml version does not match _version.py", file=sys.stderr)
        return 1
    print(f"Version {version} is consistent")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
