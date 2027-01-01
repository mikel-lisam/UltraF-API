#!/usr/bin/env python3
"""Report declared dependencies and run pip-audit on Python dependencies.

By default this reports the declared npm and Python dependencies. Pass
``--pip-audit`` (or let the ``ultraf security`` command enable it) to also
run ``pip-audit --strict`` against the installed Python environment so
known vulnerable packages are detected.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[2]


def _python_dependencies() -> dict:
    """Return declared Python dependencies from pyproject.toml, if present."""
    pyproject = ROOT / "pyproject.toml"
    if not pyproject.is_file():
        return {}
    # Minimal TOML parsing: locate [project] dependencies.
    try:
        import tomllib
    except ImportError:  # pragma: no cover - Python < 3.11
        return {}
    with pyproject.open("rb") as handle:
        data = tomllib.load(handle)
    project = data.get("project", {})
    deps = list(project.get("dependencies", []))
    for extra_deps in project.get("optional-dependencies", {}).values():
        deps.extend(extra_deps)
    return {"python": len(deps)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pip-audit", action="store_true", default=True,
                        help="Run pip-audit on the Python environment (default)")
    parser.add_argument("--no-pip-audit", dest="pip_audit", action="store_false",
                        help="Skip pip-audit; only report declared dependencies")
    args = parser.parse_args(argv)

    package = json.loads((ROOT / "studio-ui/package.json").read_text())
    dependencies = {**package.get("dependencies", {}), **package.get("devDependencies", {})}
    print(f"Declared npm dependencies: {len(dependencies)}")

    python_deps = _python_dependencies()
    if python_deps:
        print(f"Declared Python dependencies: {python_deps['python']}")

    if not args.pip_audit:
        return 0

    if shutil.which("pip-audit") is None:
        print(
            "pip-audit is not installed; skipping Python vulnerability scan. "
            "Install it with: python -m pip install pip-audit"
        )
        return 0

    return subprocess.run([shutil.which("pip-audit"), "--strict"], cwd=ROOT).returncode


if __name__ == "__main__":
    raise SystemExit(main())
