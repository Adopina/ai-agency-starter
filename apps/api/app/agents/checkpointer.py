from functools import lru_cache
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool

from app.core.config import settings

_pool: AsyncConnectionPool | None = None


def _has_configured_database() -> bool:
    url = settings.DATABASE_URL.strip()
    return bool(url) and "your-project-id" not in url


@lru_cache
def get_checkpointer() -> BaseCheckpointSaver:
    """Return a Postgres checkpointer when DATABASE_URL is configured, else MemorySaver."""
    global _pool
    if _has_configured_database():
        _pool = AsyncConnectionPool(
            conninfo=settings.DATABASE_URL,
            max_size=10,
            kwargs={"autocommit": True, "prepare_threshold": 0},
            open=False,
        )
        return AsyncPostgresSaver(_pool)
    return MemorySaver()


async def open_checkpointer_pool() -> None:
    """Open the Postgres pool and ensure checkpoint tables exist if configured."""
    checkpointer = get_checkpointer()
    if _pool is not None:
        await _pool.open()
        if isinstance(checkpointer, AsyncPostgresSaver):
            await checkpointer.setup()


async def close_checkpointer_pool() -> None:
    """Close the Postgres connection pool on application shutdown."""
    if _pool is not None:
        await _pool.close()
