from slowapi import Limiter
from slowapi.util import get_remote_address
from src.core import APP_SETTINGS

limiter:Limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=APP_SETTINGS.REDIS_URL,
)