"""Optional Redis integration."""
def is_available() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("redis") is not None
    except ImportError:
        return False

def from_url(url: str, **kwargs):
    import importlib
    redis = importlib.import_module("redis")
    return redis.Redis.from_url(url, **kwargs)
