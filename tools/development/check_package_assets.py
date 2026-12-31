#!/usr/bin/env python3
"""Verify Studio manifest references and asset files."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
ASSETS = ROOT / "python/ultraf/studio/assets"

def main() -> int:
    manifest = json.loads((ASSETS / "manifest.json").read_text())
    names = [manifest.get("entry", ""), *manifest.get("static", []), *manifest.get("icons", {}).values()]
    missing = [name for name in names if name and not (ASSETS / name).is_file()]
    if missing:
        print("Missing assets: " + ", ".join(missing), file=sys.stderr)
        return 1
    print(f"Package asset check passed ({len(names)} references)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
