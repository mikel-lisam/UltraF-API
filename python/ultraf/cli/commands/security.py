"""Security checks."""
def run() -> None:
    from pathlib import Path
    import importlib.util
    root = Path(__file__).parents[4]
    for name in ("dependency_audit.py", "license_audit.py"):
        path = root / "tools" / "security" / name
        spec = importlib.util.spec_from_file_location(path.stem, path)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if hasattr(module, "main"):
                module.main()
