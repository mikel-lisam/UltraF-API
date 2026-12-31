#!/usr/bin/env python3
"""Verify that distribution artifacts contain the expected package files."""
from __future__ import annotations
import argparse
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parents[1]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", default=str(ROOT / "dist"))
    args = parser.parse_args(argv)
    artifacts = list(Path(args.dist).glob("*.whl")) + list(Path(args.dist).glob("*.tar.gz"))
    if not artifacts:
        print("No distribution artifacts found", file=sys.stderr)
        return 1
    for artifact in artifacts:
        if artifact.suffix == ".whl":
            with zipfile.ZipFile(artifact) as archive:
                names = archive.namelist()
            if not any(name.endswith("ultraf/__init__.py") for name in names):
                print(f"{artifact} does not contain ultraf/__init__.py", file=sys.stderr)
                return 1
        print(f"Verified {artifact.name}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
