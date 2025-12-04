import redis
import os

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))

# Initialize Redis client
# decode_responses=True ensures we get strings back, not bytes
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

FAILED_SEARCH_KEY = "failed_search_count:live"

def increment_failed_search():
    """Increments the global counter for failed searches."""
    try:
        r.incr(FAILED_SEARCH_KEY)
    except redis.RedisError as e:
        print(f"Redis error: {e}")

def get_failed_counts():
    """Returns the current count of failed searches."""
    try:
        count = r.get(FAILED_SEARCH_KEY)
        return int(count) if count else 0
    except redis.RedisError as e:
        print(f"Redis error: {e}")
        return 0
