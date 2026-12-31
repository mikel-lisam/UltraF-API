class DependencyOverrides(dict):
    def override(self, dependency, replacement):
        self[dependency] = replacement
        return replacement

    def reset(self) -> None:
        self.clear()
