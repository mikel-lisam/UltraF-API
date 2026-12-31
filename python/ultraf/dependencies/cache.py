class DependencyCache(dict):
    def get_or_compute(self, key, factory):
        if key not in self:
            self[key] = factory()
        return self[key]
