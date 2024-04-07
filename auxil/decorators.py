import time
from functools import wraps
from typing import Callable
from auxil.logist import LOG

def retry_on_failure(max_attempts=9999, delay_seconds=1 , exponential = 1 , can_fail = False):
    def decorator_retry(func:Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            while attempts < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    LOG.error(f"Error on {func.__name__} Retry : {attempts + 1} ({e})")
                    attempts += 1
                    time.sleep(delay_seconds * exponential ** attempts)
                # raise Exception(f"Exceeded maximum attempts ({max_attempts})")

            if not can_fail:
                return func(*args, **kwargs)
        return wrapper
    
    return decorator_retry