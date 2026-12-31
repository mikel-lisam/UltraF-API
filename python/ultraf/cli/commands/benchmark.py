"""Run benchmark scenarios from a source checkout."""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path


def run(scenario: str | None = None) -> None:
    scenarios = Path(__file__).resolve().parents[4] / "benchmarks" / "scenarios"
    if not scenarios.is_dir():
        raise FileNotFoundError(
            "Benchmark scenarios are available in a source checkout, not an installed wheel"
        )
    paths = sorted(scenarios.glob("*.py"))
    if scenario:
        paths = [path for path in paths if path.stem == scenario]
        if not paths:
            raise ValueError(f"Unknown benchmark scenario: {scenario}")
    for path in paths:
        digest = hashlib.sha256(str(path).encode()).hexdigest()[:12]
        name = f"_ultraf_benchmark_{path.stem}_{digest}"
        spec = importlib.util.spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load benchmark scenario: {path}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        if hasattr(module, "run"):
            module.run()


__all__ = ["run"]
