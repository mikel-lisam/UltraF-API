"""Optional Celery integration."""
def is_available() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("celery") is not None
    except ImportError:
        return False

def task(function=None, **kwargs):
    def decorator(func):
        try:
            import importlib
            shared_task = importlib.import_module("celery").shared_task
            return shared_task(**kwargs)(func)
        except ImportError:
            return func
    return decorator(function) if function else decorator
