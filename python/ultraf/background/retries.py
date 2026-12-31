"""Retry decorators with exponential backoff and jitter."""
from __future__ import annotations

import asyncio
import inspect
import random
import time
from functools import wraps


def retry(
    attempts: int = 3,
    delay: float = 0.1,
    backoff: float = 2,
    exceptions=(Exception,),
):
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if delay < 0 or backoff < 1:
        raise ValueError("delay must be non-negative and backoff must be at least 1")

    def decorator(function):
        if inspect.iscoroutinefunction(function):
            @wraps(function)
            async def async_wrapper(*args, **kwargs):
                for attempt in range(attempts):
                    try:
                        return await function(*args, **kwargs)
                    except exceptions:
                        if attempt == attempts - 1:
                            raise
                        await asyncio.sleep(
                            delay * (backoff**attempt) + random.random() * 0.01
                        )

            return async_wrapper

        @wraps(function)
        def sync_wrapper(*args, **kwargs):
            for attempt in range(attempts):
                try:
                    return function(*args, **kwargs)
                except exceptions:
                    if attempt == attempts - 1:
                        raise
                    time.sleep(delay * (backoff**attempt))

        return sync_wrapper

    return decorator


__all__ = ["retry"]
