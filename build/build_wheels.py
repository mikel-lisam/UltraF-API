#!/usr/bin/env python3
"""Build wheels and/or a source distribution."""
from __future__ import annotations
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdist-only", action="store_true")
    parser.add_argument("--wheel-only", action="store_true")
    parser.add_argument("--skip-studio", action="store_true", help="reuse staged Studio assets")
    args = parser.parse_args(argv)
    try:
        import build  # noqa: F401
    except ImportError:
        print("Install the 'build' package first: python -m pip install build", file=sys.stderr)
        return 1
    if not args.skip_studio:
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_studio.py")], cwd=ROOT, check=True)
    command = [sys.executable, "-m", "build"]
    if args.sdist_only:
        command.append("--sdist")
    elif args.wheel_only:
        command.append("--wheel")
    else:
        command.append("--outdir")
        command.append(str(ROOT / "dist"))
    return subprocess.run(command, cwd=ROOT).returncode

if __name__ == "__main__":
    raise SystemExit(main())
