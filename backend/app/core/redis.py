from redis import Redis
from redis.exceptions import RedisError

from app.core.config import settings


redis_client = Redis.from_url(settings.redis_url, decode_responses=True)


def safe_redis_call(default=None):
    def decorator(func):
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except RedisError:
                return default

        return wrapper

    return decorator
