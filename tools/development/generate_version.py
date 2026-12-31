#!/usr/bin/env python3
"""Read or update the package version."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).parents[2]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", dest="version")
    args = parser.parse_args(argv)
    path = ROOT / "python/ultraf/_version.py"
    if args.version:
        if not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", args.version):
            parser.error("Version must use major.minor.patch format")
        path.write_text(f'__version__ = "{args.version}"\n__all__ = ["__version__"]\n')
    namespace = {}
    exec(path.read_text(), namespace)
    print(namespace["__version__"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
