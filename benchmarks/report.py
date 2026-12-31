#!/usr/bin/env python3
"""Print a benchmark report and optionally compare it with a baseline."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", nargs="?", default="benchmarks/results/current.json")
    parser.add_argument("--baseline")
    args = parser.parse_args(argv)
    result = json.loads(Path(args.result).read_text())
    baseline = json.loads(Path(args.baseline).read_text()) if args.baseline else None
    print(f"{'Scenario':24} {'Mean (ms)':>12} {'Median (ms)':>12} {'vs baseline':>14}")
    for name, values in result.get("scenarios", {}).items():
        comparison = "—"
        if baseline and name in baseline.get("scenarios", {}):
            base = baseline["scenarios"][name].get("mean_ms")
            if base:
                comparison = f"{((values['mean_ms'] / base) - 1) * 100:+.1f}%"
        print(f"{name:24} {values['mean_ms']:12.3f} {values['median_ms']:12.3f} {comparison:>14}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
