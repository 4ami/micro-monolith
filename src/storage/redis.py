from redis.asyncio import Redis
import redis.exceptions
from src.core import APP_SETTINGS

redis_client:Redis = Redis(
    host=APP_SETTINGS.REDIS_HOST,
    port=APP_SETTINGS.REDIS_PORT,
    db=APP_SETTINGS.REDIS_DB,
    decode_responses=True,
    max_connections=50,
)

async def ping_redis() -> dict:
    from time import time
    s = time()
    try:
        isConnected = await redis_client.ping()
        e = time()
        elapsed = round((e - s) * 1000, 4)
        return {
            "status": "connected",
            "state": "ready" if isConnected else "not ready",
            "responseTimeMS": elapsed
        }
    except redis.exceptions.ConnectionError as e:
        e = time()
        elapsed = round((e - s) * 1000, 4)
        return {
            "status": "unreachable",
            "message": str(e),
            "responseTimeMS": elapsed
        }