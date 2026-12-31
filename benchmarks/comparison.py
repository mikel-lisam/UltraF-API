#!/usr/bin/env python3
"""Run benchmark scenarios and write a JSON report."""
from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "python"))


def load_scenario(name: str):
    path = ROOT / "benchmarks" / "scenarios" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"ultraf_benchmark_{name}", path)
    if spec is None or spec.loader is None:
        raise ImportError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not hasattr(module, "run"):
        raise AttributeError(f"{name} does not expose run()")
    return module


def measure(module, iterations: int, warmup: int) -> dict:
    for _ in range(warmup):
        module.run()
    samples = []
    for _ in range(iterations):
        started = time.perf_counter()
        module.run()
        samples.append((time.perf_counter() - started) * 1000)
    return {
        "iterations": iterations,
        "mean_ms": statistics.mean(samples),
        "median_ms": statistics.median(samples),
        "min_ms": min(samples),
        "max_ms": max(samples),
        "samples_ms": samples,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=100)
    parser.add_argument("--warmup", type=int, default=10)
    parser.add_argument("--scenario", action="append", dest="scenarios")
    parser.add_argument("--output", default=str(ROOT / "benchmarks/results/current.json"))
    args = parser.parse_args(argv)
    scenario_dir = ROOT / "benchmarks" / "scenarios"
    names = args.scenarios or sorted(path.stem for path in scenario_dir.glob("*.py"))
    results = {}
    for name in names:
        print(f"Running {name}…")
        results[name] = measure(load_scenario(name), args.iterations, args.warmup)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"version": 1, "scenarios": results}, indent=2) + "\n")
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
