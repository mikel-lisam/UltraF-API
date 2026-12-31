"""Dependency graph inspection."""
import inspect

from .injection import Depends


class DependencyGraph:
    def __init__(self, root) -> None:
        self.root = root

    def nodes(self) -> list:
        result = []
        seen = set()
        def visit(fn):
            if fn in seen:
                return
            seen.add(fn)
            result.append(fn)
            for parameter in inspect.signature(fn).parameters.values():
                if isinstance(parameter.default, Depends) and parameter.default.dependency:
                    visit(parameter.default.dependency)
        visit(self.root)
        return result
