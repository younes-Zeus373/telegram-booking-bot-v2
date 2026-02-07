import os
import asyncpg
from typing import Optional

_pool: Optional[asyncpg.Pool] = None


async def connect():
    """
    Create a global asyncpg connection pool.
    Should be called once at application startup.
    """
    global _pool

    if _pool is not None:
        return _pool

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is not set")

    _pool = await asyncpg.create_pool(
        dsn=database_url,
        min_size=1,
        max_size=5
    )

    return _pool


async def disconnect():
    """
    Close the connection pool.
    Should be called on application shutdown.
    """
    global _pool

    if _pool:
        await _pool.close()
        _pool = None


def get_pool() -> asyncpg.Pool:
    """
    Return the active connection pool.
    """
    if _pool is None:
        raise RuntimeError("Database pool is not initialized")

    return _pool
