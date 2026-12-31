#!/usr/bin/env python3
"""Validate release metadata and optionally set a new version."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version")
    args = parser.parse_args(argv)
    version_file = ROOT / "python/ultraf/_version.py"
    current = re.search(r'__version__\s*=\s*["\']([^"\']+)', version_file.read_text()).group(1)
    version = args.version or current
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        parser.error("Release version must use major.minor.patch format")
    if args.version:
        version_file.write_text(f'__version__ = "{version}"\n__all__ = ["__version__"]\n')
    changelog = (ROOT / "CHANGELOG.md").read_text()
    if version not in changelog:
        print(f"Warning: CHANGELOG.md does not mention {version}")
    print(f"Prepared release metadata for {version}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
