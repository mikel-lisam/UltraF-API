#!/usr/bin/env python3
"""Install and build the Studio UI."""
from __future__ import annotations
import argparse
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-install", action="store_true")
    args = parser.parse_args(argv)
    directory = ROOT / "studio-ui"
    # Resolve npm to its full path. On Windows npm is a .cmd shim that
    # subprocess cannot find by bare name (WinError 2); shutil.which handles
    # the PATHEXT resolution so the build works on all platforms.
    npm = shutil.which("npm")
    if npm is None:
        parser.error("npm is not installed or not on PATH")
    if not args.skip_install:
        result = subprocess.run([npm, "ci", "--ignore-scripts"], cwd=directory)
        if result.returncode:
            return result.returncode
    return subprocess.run([npm, "run", "build"], cwd=directory).returncode

if __name__ == "__main__":
    raise SystemExit(main())
