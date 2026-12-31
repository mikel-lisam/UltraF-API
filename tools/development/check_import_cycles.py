#!/usr/bin/env python3
"""Detect simple import cycles in the Python package."""
from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).parents[2]
PACKAGE = ROOT / "python" / "ultraf"

def module_name(path: Path) -> str:
    relative = path.relative_to(PACKAGE).with_suffix("")
    parts = list(relative.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return "ultraf" + ("." + ".".join(parts) if parts else "")

def main() -> int:
    graph = {}
    for path in PACKAGE.rglob("*.py"):
        name = module_name(path)
        imports = set()
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and node.level:
                base = name.split(".")[:-node.level]
                if node.module:
                    base.append(node.module)
                imports.add(".".join(base))
            elif isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names if alias.name.startswith("ultraf"))
        graph[name] = imports
    visiting, visited = set(), set()
    def visit(name: str) -> bool:
        if name in visiting:
            return True
        if name in visited:
            return False
        visiting.add(name)
        for dependency in graph.get(name, set()):
            if dependency in graph and visit(dependency):
                return True
        visiting.remove(name)
        visited.add(name)
        return False
    cycles = [name for name in graph if visit(name)]
    if cycles:
        print("Import cycles detected involving: " + ", ".join(cycles), file=sys.stderr)
        return 1
    print("No Python import cycles detected")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
