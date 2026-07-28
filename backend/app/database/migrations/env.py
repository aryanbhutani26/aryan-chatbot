"""
Alembic environment configuration for Project Sanju.

Key decisions:
  - Uses SQLAlchemy's async engine (asyncpg driver).
  - Imports all models so Alembic can detect schema changes
    automatically via --autogenerate.
  - DATABASE_URL is read from the application's Settings object
    (which reads from .env), keeping configuration in one place.
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine

# Import Base and all models so Alembic sees the full schema.
from app.database.base import Base
from app.database.models import (  # noqa: F401 — side-effect imports register models
    Conversation,
    Memory,
    Message,
    Reflection,
    TimelineEvent,
)

# Alembic config object — gives access to the .ini file values.
config = context.config

# Configure Python logging from the alembic.ini [loggers] section.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# The metadata object that Alembic inspects for --autogenerate.
target_metadata = Base.metadata


def get_url() -> str:
    """
    Return the database URL from the application settings.

    Falls back to the sqlalchemy.url value in alembic.ini if the
    environment variable is not set (e.g. during offline mode).
    """
    from app.core.config import get_settings

    settings = get_settings()
    url = settings.database_url or config.get_main_option("sqlalchemy.url", "")

    # Ensure asyncpg driver is used.
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+asyncpg://", 1)

    return url


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.

    Generates SQL scripts without connecting to the database.
    Useful for reviewing migrations before applying them.
    """
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):  # type: ignore[no-untyped-def]
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """
    Run migrations in 'online' mode against a live database.

    Uses an async engine so we stay consistent with the rest of
    the application's asyncpg-based connection strategy.
    """
    connectable = create_async_engine(
        get_url(),
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
