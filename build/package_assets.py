#!/usr/bin/env python3
"""Copy packaged Studio assets into a distribution directory."""
from __future__ import annotations
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).parents[1]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(ROOT / "build" / "assets"))
    args = parser.parse_args(argv)
    source = ROOT / "python" / "ultraf" / "studio" / "assets"
    destination = Path(args.output)
    if not source.is_dir():
        parser.error(f"Asset directory not found: {source}")
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)
    print(f"Packaged {sum(1 for path in destination.rglob('*') if path.is_file())} assets in {destination}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
