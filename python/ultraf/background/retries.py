"""Retry decorators with exponential backoff."""
import asyncio
import inspect
import random

def retry(attempts: int = 3, delay: float = 0.1, backoff: float = 2, exceptions=(Exception,)):
    def decorator(function):
        if inspect.iscoroutinefunction(function):
            async def async_wrapper(*args, **kwargs):
                for attempt in range(attempts):
                    try:
                        return await function(*args, **kwargs)
                    except exceptions:
                        if attempt == attempts - 1:
                            raise
                        await asyncio.sleep(delay * (backoff ** attempt) + random.random() * 0.01)
            return async_wrapper
        def sync_wrapper(*args, **kwargs):
            import time
            for attempt in range(attempts):
                try:
                    return function(*args, **kwargs)
                except exceptions:
                    if attempt == attempts - 1:
                        raise
                    time.sleep(delay * (backoff ** attempt))
        return sync_wrapper
    return decorator
