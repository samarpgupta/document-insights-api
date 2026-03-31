import redis.asyncio as redis
from app.config import REDIS_HOST, REDIS_PORT, CACHE_TTL

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


async def get_active_jobs(user_id):
    return int(await r.get(f"user:{user_id}:active") or 0)


async def increment_jobs(user_id):
    await r.incr(f"user:{user_id}:active")


async def decrement_jobs(user_id):
    await r.decr(f"user:{user_id}:active")


async def get_cache(content_hash):
    return await r.get(f"cache:{content_hash}")


async def set_cache(content_hash, summary):
    await r.set(f"cache:{content_hash}", summary, ex=CACHE_TTL)