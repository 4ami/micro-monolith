from fastapi import FastAPI, status
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from src.storage import redis_client
from src.core import limiter


"""
[Project Template] API Entry Point

This module initializes the FastAPI application, configures global middlewares, 
attaches specialized exception handlers, and defines the core health check 
infrastructure. It manages the lifecycle of external resource connections 
(Redis) to ensure system stability.
"""

@asynccontextmanager
async def lifespan(app:FastAPI):
    """
    Manages the application lifecycle events.
    
    Performs a connectivity check (PING) to Redis on startup and ensures 
    graceful closure of the connection pool during shutdown.
    """

    await redis_client.ping()

    FastAPICache.init(
        backend=RedisBackend(redis=redis_client),
        # prefix="[Project Name]" # **Optional**: you may add prefix for your cache.
    )

    # add rate limiter to fastapi state
    app.state.limiter = limiter

    yield
    await redis_client.close()


# --- Application Configuration ---

app:FastAPI = FastAPI(
    lifespan=lifespan,
    title= "[Project Template] Micro-Monolith API",
    description="The backend service template. Provices core and centralized functionalities.",
    version="1.0.0",
    openapi_tags=[
        {"name": "Health Check", "description": "Checks the API server status alongside with API and its dependencies."},
    ]
)

# --- Middleware Setup ---

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # TODO: change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# --- Exception Handling Perimeter ---

from slowapi.errors import RateLimitExceeded
from fastapi.exceptions import HTTPException, RequestValidationError
from pydantic import ValidationError
from src.core import (
    http_exceptions_handler, validation_exception_handler, universal_exception_handler, 
    value_error_exception_handler, rate_limit_exception_handler, RateLimitException,
    limit_exceed_exception_handler)

"""
Global Exception Handlers
Routes specific error types to localized translation and formatting logic.
Ensures consistent API response schemas for frontend consumption.
"""

# app.add_exception_handler(RateLimitException, rate_limit_exception_handler)
app.add_exception_handler(RateLimitExceeded, limit_exceed_exception_handler)
app.add_exception_handler(HTTPException, http_exceptions_handler)
app.add_exception_handler(ValidationError, validation_exception_handler)
app.add_exception_handler(RequestValidationError, value_error_exception_handler)
app.add_exception_handler(Exception, universal_exception_handler)

# --- System Diagnostics ---

import src.storage as storage


@app.get(
    path='/xyz', 
    tags=['Health Check'], 
    summary="API Health Check [Public]",
    status_code=status.HTTP_200_OK
)
async def health_check():
    """
    Comprehensive System Health Check.
    
    Probes primary dependencies (Redis, PostgreSQL), measures round-trip 
    latency, and classifies performance based on predefined thresholds.

    :return: Status dictionary with dependency health, latency metrics, and server timestamp.
    """
    from time import time
    s = time()

    postgres_health = await storage.ping_postgres()
    redis_health = await storage.ping_redis()

    postgres_health.update({
        "latency": "red" if not postgres_health.get("responseTimeMS") 
        else storage.classify_latency(
            ms=postgres_health.get("responseTimeMS", 0),
            green=storage.LATENCY_THRESHOLDS['database']['green'],
            yellow=storage.LATENCY_THRESHOLDS['database']['yellow']
        )
    })

    redis_health.update({
        "latency": "red" if not redis_health.get("responseTimeMS") 
        else storage.classify_latency(
            ms=redis_health.get("responseTimeMS", 0),
            green=storage.LATENCY_THRESHOLDS['redis']['green'],
            yellow=storage.LATENCY_THRESHOLDS['redis']['yellow']
        )
    })
    
    e = time()
    return {
        "status": "Ok",
        "redis": redis_health,
        "database": postgres_health,
        "timestamps": datetime.now(tz=timezone.utc),
        "responseTimeMS": round((e - s) * 1000, 4)
    }


# --- Router Registration ---

# from src.api.v1 import api_v1_router

# app.include_router(router=api_v1_router)