from .postgres import GET_ASYNC_POSTGRES, ping_postgres
from .redis import redis_client, ping_redis
from .latency_class import LATENCY_THRESHOLDS, classify_latency