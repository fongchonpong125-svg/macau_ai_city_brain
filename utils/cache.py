"""小型記憶體快取，供非 Streamlit 場景重用。"""
from __future__ import annotations

import time
from functools import wraps


def ttl_cache(seconds: int = 300):
    def decorator(func):
        store = {}

        @wraps(func)
        def wrapper(*args, **kwargs):
            key = repr((args, sorted(kwargs.items())))
            value, created = store.get(key, (None, 0))
            if time.time() - created < seconds:
                return value
            value = func(*args, **kwargs)
            store[key] = (value, time.time())
            return value

        return wrapper
    return decorator
