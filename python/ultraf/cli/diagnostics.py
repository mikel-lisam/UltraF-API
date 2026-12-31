"""CLI diagnostics."""
import importlib.util
import sys

def load_app(location: str):
    """Load ``path/to/file.py:app`` or ``module:app``."""
    if ":" not in location:
        raise ValueError("Application location must be in the form path.py:app")
    path, attribute = location.rsplit(":", 1)
    if path.endswith(".py"):
        from pathlib import Path
        import importlib.util
        file = Path(path).resolve()
        spec = importlib.util.spec_from_file_location(file.stem, file)
        if spec is None or spec.loader is None:
            raise ImportError(path)
        module = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(file.parent))
        spec.loader.exec_module(module)
    else:
        import importlib
        module = importlib.import_module(path)
    return getattr(module, attribute)

def doctor() -> dict:
    return {"python": sys.version.split()[0], "native": importlib.util.find_spec("ultraf._native") is not None}
