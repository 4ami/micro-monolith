from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine, create_async_engine
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator
from src.core import APP_SETTINGS
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.sql import text

async_engine:AsyncEngine = create_async_engine(
    url=APP_SETTINGS.ASYNC_DB_URL,
    echo=False,
    pool_size=30,
    max_overflow=20,
    pool_timeout=30,
    pool_recycle=3600,
    pool_pre_ping=True,
)

DBAsyncSession = sessionmaker(bind=async_engine, autoflush=False, expire_on_commit=False, class_=AsyncSession)

async def GET_ASYNC_POSTGRES() -> AsyncGenerator[AsyncSession, None]:
    async with DBAsyncSession() as s:
        try:
            yield s
        except Exception as e:
            await s.rollback()
            raise

async def ping_postgres():
    from time import time
    s = time()
    try:
        async with async_engine.connect() as con:
            await con.execute(text("SELECT 1"))
        e = time()
        elapsed = round((e - s) * 1000, 4)
        return {
            "status": "connected",
            "state": "ready",
            "responseTimeMS": elapsed
        }
    except SQLAlchemyError as e:
        e = time()
        elapsed = round((e - s) * 1000, 4)
        return {
            "status": "unreachable",
            "reason": str(e),
            "responseTimeMS": elapsed
        }