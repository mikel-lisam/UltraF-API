#!/usr/bin/env python3
"""Verify native source layout or invoke a native build check."""
from pathlib import Path
import argparse
import subprocess

ROOT = Path(__file__).parents[2]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args(argv)
    required = [ROOT / "Cargo.toml", ROOT / "native/c/ultraf-sys/CMakeLists.txt"]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        print("Missing native files: " + ", ".join(missing))
        return 1
    if args.build:
        return subprocess.run(["cargo", "check", "--workspace"], cwd=ROOT).returncode
    print("Native source layout is valid")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
