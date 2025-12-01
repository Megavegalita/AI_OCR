"""Database connection and utilities."""

import asyncpg
from redis.asyncio import Redis

from app.config import get_settings

settings = get_settings()

# Global connection pools
_db_pool: asyncpg.Pool | None = None
_redis_client: Redis | None = None


async def get_db_pool() -> asyncpg.Pool:
    """Get database connection pool."""
    global _db_pool
    if _db_pool is None:
        _db_pool = await asyncpg.create_pool(
            settings.database_url,
            min_size=1,
            max_size=settings.database_pool_size,
            max_queries=50000,
            max_inactive_connection_lifetime=300,
        )
    return _db_pool


async def close_db_pool() -> None:
    """Close database connection pool."""
    global _db_pool
    if _db_pool:
        await _db_pool.close()
        _db_pool = None


async def get_redis_client() -> Redis:
    """Get Redis client."""
    global _redis_client
    if _redis_client is None:
        _redis_client = Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            decode_responses=True,
        )
    return _redis_client


async def close_redis_client() -> None:
    """Close Redis client."""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


async def check_database_connection() -> bool:
    """Check database connection."""
    try:
        pool = await get_db_pool()
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        return True
    except Exception:
        return False


async def check_redis_connection() -> bool:
    """Check Redis connection."""
    try:
        redis_client = await get_redis_client()
        await redis_client.ping()
        return True
    except Exception:
        return False

