"""
Timeline event repository.

Responsible for all database operations on the TimelineEvent model.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import TimelineEvent

logger = get_logger(__name__)


class TimelineRepository:
    """Data access layer for timeline events."""

    async def create(
        self,
        session: AsyncSession,
        *,
        conversation_id: uuid.UUID | None,
        event_type: str,
        title: str,
        description: str,
        person_involved: str | None = None,
        event_date: str | None = None,
        importance: int = 5,
        emotion: str | None = None,
    ) -> TimelineEvent:
        """Create and persist a new timeline event."""
        event = TimelineEvent(
            conversation_id=conversation_id,
            event_type=event_type,
            title=title,
            description=description,
            person_involved=person_involved,
            event_date=event_date,
            importance=importance,
            emotion=emotion,
        )
        session.add(event)
        await session.flush()
        await session.refresh(event)
        logger.debug(
            "timeline_event_created",
            event_id=str(event.id),
            event_type=event_type,
        )
        return event

    async def get_by_conversation(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
    ) -> list[TimelineEvent]:
        """Return all timeline events for a conversation."""
        stmt = (
            select(TimelineEvent)
            .where(TimelineEvent.conversation_id == conversation_id)
            .order_by(TimelineEvent.created_at.desc())
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_recent(
        self,
        session: AsyncSession,
        *,
        limit: int = 20,
    ) -> list[TimelineEvent]:
        """Return the most recent timeline events across all conversations."""
        stmt = (
            select(TimelineEvent)
            .order_by(TimelineEvent.created_at.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_type(
        self,
        session: AsyncSession,
        event_type: str,
        *,
        limit: int = 50,
    ) -> list[TimelineEvent]:
        """Return timeline events filtered by type."""
        stmt = (
            select(TimelineEvent)
            .where(TimelineEvent.event_type == event_type)
            .order_by(TimelineEvent.created_at.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def count(self, session: AsyncSession) -> int:
        """Return total count of timeline events."""
        from sqlalchemy import func
        stmt = select(func.count()).select_from(TimelineEvent)
        result = await session.execute(stmt)
        return result.scalar_one() or 0

    async def delete(
        self,
        session: AsyncSession,
        event_id: uuid.UUID,
    ) -> bool:
        """Delete a timeline event. Returns True if it existed."""
        stmt = select(TimelineEvent).where(TimelineEvent.id == event_id)
        result = await session.execute(stmt)
        event = result.scalar_one_or_none()
        if event is None:
            return False
        await session.delete(event)
        await session.flush()
        return True
