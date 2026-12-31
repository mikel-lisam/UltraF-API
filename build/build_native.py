#!/usr/bin/env python3
"""Build the Rust workspace, optionally in release mode."""
from __future__ import annotations
import argparse
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", action="store_true")
    parser.add_argument("--check", action="store_true", help="Run cargo check instead of building")
    args = parser.parse_args(argv)
    if not shutil.which("cargo"):
        parser.error("cargo is required to build the native workspace")
    command = ["cargo", "check" if args.check else "build", "--workspace"]
    if args.release:
        command.append("--release")
    return subprocess.run(command, cwd=ROOT).returncode

if __name__ == "__main__":
    raise SystemExit(main())
