from app.config import get_settings

settings = get_settings()

# In-memory cache fallback when Redis is not available
_memory_cache: dict = {}

try:
    import redis
    redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    redis_client.ping()
except Exception:
    redis_client = None


class FallbackCache:
    """Simple in-memory cache for when Redis is unavailable."""

    def get(self, key: str):
        import time
        entry = _memory_cache.get(key)
        if entry and entry["exp"] > time.time():
            return entry["val"]
        if entry:
            del _memory_cache[key]
        return None

    def setex(self, key: str, ttl: int, value: str):
        import time
        _memory_cache[key] = {"val": value, "exp": time.time() + ttl}

    def ping(self):
        return True


def get_redis():
    if redis_client:
        return redis_client
    return FallbackCache()
