#!/usr/bin/env python3
"""Build the React Studio and stage it as UltraF package data.

The staged ``ui`` directory is intentionally ignored by Git.  Release builds run
this script before Maturin so the wheel contains a real embedded Studio while
source checkouts remain free of generated bundles.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
UI = ROOT / "studio-ui"
STAGED = ROOT / "python" / "ultraf" / "studio" / "assets" / "ui"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-install", action="store_true", help="reuse an existing npm ci install")
    args = parser.parse_args(argv)
    if not (UI / "package.json").is_file():
        parser.error("studio-ui/package.json is missing")
    if not args.skip_install:
        subprocess.run(["npm", "ci"], cwd=UI, check=True)
    environment = dict(os.environ)
    environment["ULTRAF_STUDIO_BASE"] = "/studio/"
    subprocess.run(["npm", "run", "build"], cwd=UI, env=environment, check=True)
    if STAGED.exists():
        shutil.rmtree(STAGED)
    shutil.copytree(UI / "dist", STAGED)
    print(f"Staged embedded Studio in {STAGED.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
