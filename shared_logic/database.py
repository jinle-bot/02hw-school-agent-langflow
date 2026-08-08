from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine


DATABASE_URL = (
    "postgresql+psycopg://"
    "admin:password@postgres:5432/db_school"
)


@lru_cache(maxsize=1)
def get_async_engine() -> AsyncEngine:
    return create_async_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )
