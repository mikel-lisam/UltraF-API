"""Run repository security checks from a source checkout."""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path


def run() -> int:
    root = Path(__file__).resolve().parents[4]
    for name in ("dependency_audit.py", "license_audit.py"):
        path = root / "tools" / "security" / name
        if not path.is_file():
            raise FileNotFoundError(
                f"Security check is available in a source checkout: {path}"
            )
        digest = hashlib.sha256(str(path).encode()).hexdigest()[:12]
        module_name = f"_ultraf_security_{path.stem}_{digest}"
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load security check: {path}")
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        spec.loader.exec_module(module)
        if not hasattr(module, "main"):
            raise AttributeError(f"Security check has no main function: {path}")
        result = module.main([]) if name == "dependency_audit.py" else module.main()
        if result:
            return int(result)
    return 0


__all__ = ["run"]
