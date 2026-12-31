"""Run benchmark scenarios."""
def run(scenario: str | None = None) -> None:
    from pathlib import Path
    import importlib.util
    scenarios = Path(__file__).parents[4] / "benchmarks" / "scenarios"
    for path in scenarios.glob("*.py"):
        if scenario and path.stem != scenario:
            continue
        spec = importlib.util.spec_from_file_location(path.stem, path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if hasattr(module, "run"):
                module.run()
