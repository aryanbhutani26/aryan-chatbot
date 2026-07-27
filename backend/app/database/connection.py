"""
Async SQLAlchemy engine factory.

Creates a single shared engine for the entire application lifetime.
The engine is initialised once during application startup (lifespan)
and disposed on shutdown.

Design decisions:
  - asyncpg driver for full async I/O (no thread-pool workarounds).
  - echo=False in production; set DEBUG=true to enable SQL logging.
  - pool_pre_ping ensures stale connections are detected and replaced.
"""

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

_engine: AsyncEngine | None = None


def get_engine() -> AsyncEngine:
    """
    Return the shared async engine.

    Raises RuntimeError if the engine has not been initialised yet.
    Call create_engine_instance() during application startup first.
    """
    if _engine is None:
        raise RuntimeError(
            "Database engine has not been initialised. "
            "Ensure create_engine_instance() is called during startup."
        )
    return _engine


def create_engine_instance() -> AsyncEngine:
    """
    Create and cache the async SQLAlchemy engine.

    Safe to call multiple times — returns the cached instance
    on subsequent calls.
    """
    global _engine

    if _engine is not None:
        return _engine

    settings = get_settings()

    if not settings.database_url:
        raise ValueError(
            "DATABASE_URL is not set. "
            "Please add it to your .env file before starting the server."
        )

    # Ensure the URL uses the asyncpg driver.
    url = settings.database_url
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+asyncpg://", 1)

    _engine = create_async_engine(
        url,
        echo=settings.debug,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )

    logger.info("database_engine_created", driver="asyncpg")
    return _engine


async def dispose_engine() -> None:
    """Dispose the engine and release all connections."""
    global _engine
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        logger.info("database_engine_disposed")
