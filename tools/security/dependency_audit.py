#!/usr/bin/env python3
"""Report declared dependencies and optionally run pip-audit."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[2]

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pip-audit", action="store_true")
    args = parser.parse_args(argv)
    package = json.loads((ROOT / "studio-ui/package.json").read_text())
    dependencies = {**package.get("dependencies", {}), **package.get("devDependencies", {})}
    print(f"Declared npm dependencies: {len(dependencies)}")
    if args.pip_audit:
        return subprocess.run(["pip-audit", "--strict"], cwd=ROOT).returncode
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
