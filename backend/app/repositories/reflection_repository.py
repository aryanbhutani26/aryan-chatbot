"""
Reflection repository.

Responsible for all database operations on the Reflection model.
Reflections are append-only — they are never updated or deleted
in normal operation.
"""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import Reflection, ReflectionType

logger = get_logger(__name__)


class ReflectionRepository:
    """Data access layer for reflection summaries."""

    async def create(
        self,
        session: AsyncSession,
        *,
        summary: str,
        reflection_type: ReflectionType = ReflectionType.SUMMARY,
    ) -> Reflection:
        """Create and persist a new reflection."""
        reflection = Reflection(
            summary=summary,
            reflection_type=reflection_type,
        )
        session.add(reflection)
        await session.flush()
        await session.refresh(reflection)
        logger.debug("reflection_created", reflection_id=str(reflection.id))
        return reflection

    async def get_all(
        self,
        session: AsyncSession,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Reflection]:
        """Return all reflections ordered by most recent first."""
        stmt = (
            select(Reflection)
            .order_by(Reflection.generated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_latest(
        self,
        session: AsyncSession,
    ) -> Reflection | None:
        """Return the most recently generated reflection."""
        stmt = (
            select(Reflection)
            .order_by(Reflection.generated_at.desc())
            .limit(1)
        )
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def count(
        self,
        session: AsyncSession,
    ) -> int:
        """
        Return the total number of reflections stored.

        Used by the ReflectionService to decide when to generate
        the next reflection based on REFLECTION_THRESHOLD.
        """
        stmt = select(func.count()).select_from(Reflection)
        result = await session.execute(stmt)
        return result.scalar_one()
