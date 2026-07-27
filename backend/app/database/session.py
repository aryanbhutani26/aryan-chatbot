"""
Async session factory and FastAPI dependency.

Every repository receives an AsyncSession injected by FastAPI's
dependency injection system. Sessions are never created inside
repositories — this keeps them testable and transaction-safe.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.database.connection import get_engine

# Module-level session factory — created lazily on first use.
_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Return the shared session factory, creating it if necessary."""
    global _session_factory
    if _session_factory is None:
        _session_factory = async_sessionmaker(
            bind=get_engine(),
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
    return _session_factory


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields a database session.

    Usage in a route:
        async def my_route(db: AsyncSession = Depends(get_db)):
            ...

    The session is always closed after the request completes,
    even if an exception is raised.
    """
    factory = get_session_factory()
    async with factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
