"""
Memory repository.

Responsible for all database operations on the Memory model.
Memories can be created, retrieved, updated (importance, content,
embedding_id, emotion, confidence, status), and their last_referenced_at
timestamp can be touched whenever they are used in a conversation.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import Memory, MemoryCategory, MemoryStatus

logger = get_logger(__name__)


class MemoryRepository:
    """Data access layer for long-term memories."""

    async def create(
        self,
        session: AsyncSession,
        *,
        category: MemoryCategory,
        content: str,
        importance: int,
        embedding_id: uuid.UUID | None = None,
        emotion: str | None = None,
        confidence: float = 0.8,
        status: MemoryStatus = MemoryStatus.ACTIVE,
        expires_at: datetime | None = None,
        superseded_by: uuid.UUID | None = None,
    ) -> Memory:
        """Create and persist a new memory."""
        memory = Memory(
            category=category,
            content=content,
            importance=importance,
            embedding_id=embedding_id,
            emotion=emotion,
            confidence=confidence,
            status=status,
            expires_at=expires_at,
            superseded_by=superseded_by,
        )
        session.add(memory)
        await session.flush()
        await session.refresh(memory)
        logger.debug(
            "memory_created",
            memory_id=str(memory.id),
            category=category.value,
            importance=importance,
        )
        return memory

    async def get_by_id(
        self,
        session: AsyncSession,
        memory_id: uuid.UUID,
    ) -> Memory | None:
        """Return a memory by its primary key."""
        stmt = select(Memory).where(Memory.id == memory_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(
        self,
        session: AsyncSession,
        *,
        limit: int = 200,
        offset: int = 0,
    ) -> list[Memory]:
        """Return all memories ordered by importance descending."""
        stmt = (
            select(Memory)
            .order_by(Memory.importance.desc(), Memory.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_active_count(self, session: AsyncSession) -> int:
        """Return count of active memories."""
        from sqlalchemy import func
        stmt = select(func.count()).select_from(Memory).where(
            Memory.status == MemoryStatus.ACTIVE
        )
        result = await session.execute(stmt)
        return result.scalar_one() or 0

    async def get_total_count(self, session: AsyncSession) -> int:
        """Return total count of all memories."""
        from sqlalchemy import func
        stmt = select(func.count()).select_from(Memory)
        result = await session.execute(stmt)
        return result.scalar_one() or 0

    async def get_by_category(
        self,
        session: AsyncSession,
        category: MemoryCategory,
        *,
        limit: int = 50,
    ) -> list[Memory]:
        """Return memories filtered by category."""
        stmt = (
            select(Memory)
            .where(Memory.category == category)
            .order_by(Memory.importance.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_embedding_id(
        self,
        session: AsyncSession,
        embedding_id: uuid.UUID,
    ) -> Memory | None:
        """Return the memory linked to a specific Qdrant vector ID."""
        stmt = select(Memory).where(Memory.embedding_id == embedding_id)
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_ids(
        self,
        session: AsyncSession,
        memory_ids: list[uuid.UUID],
    ) -> list[Memory]:
        """
        Return multiple memories by their primary keys.

        Used by the retriever to hydrate Qdrant search results.
        Preserves order is not guaranteed — caller should re-rank.
        """
        if not memory_ids:
            return []
        stmt = select(Memory).where(Memory.id.in_(memory_ids))
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def update(
        self,
        session: AsyncSession,
        memory_id: uuid.UUID,
        *,
        content: str | None = None,
        importance: int | None = None,
        embedding_id: uuid.UUID | None = None,
        emotion: str | None = None,
        confidence: float | None = None,
        status: MemoryStatus | None = None,
        expires_at: datetime | None = None,
        superseded_by: uuid.UUID | None = None,
    ) -> Memory | None:
        """
        Update mutable fields of an existing memory.

        Only fields explicitly passed (not None) are updated.
        """
        memory = await self.get_by_id(session, memory_id)
        if memory is None:
            return None

        if content is not None:
            memory.content = content
        if importance is not None:
            memory.importance = importance
        if embedding_id is not None:
            memory.embedding_id = embedding_id
        if emotion is not None:
            memory.emotion = emotion
        if confidence is not None:
            memory.confidence = confidence
        if status is not None:
            memory.status = status
        if expires_at is not None:
            memory.expires_at = expires_at
        if superseded_by is not None:
            memory.superseded_by = superseded_by

        memory.updated_at = datetime.now(timezone.utc)
        await session.flush()
        await session.refresh(memory)
        logger.debug("memory_updated", memory_id=str(memory_id))
        return memory

    async def update_status(
        self,
        session: AsyncSession,
        memory_id: uuid.UUID,
        *,
        status: MemoryStatus,
        superseded_by: uuid.UUID | None = None,
    ) -> Memory | None:
        """Update the status and optional superseded_by FK."""
        memory = await self.get_by_id(session, memory_id)
        if memory is None:
            return None
        memory.status = status
        if superseded_by is not None:
            memory.superseded_by = superseded_by
        memory.updated_at = datetime.now(timezone.utc)
        await session.flush()
        await session.refresh(memory)
        logger.debug("memory_status_updated", memory_id=str(memory_id), status=status.value)
        return memory

    async def update_last_referenced(
        self,
        session: AsyncSession,
        memory_ids: list[uuid.UUID],
    ) -> None:
        """
        Mark a batch of memories as recently referenced.

        Called by the retriever each time memories are returned
        so the most frequently used memories can be tracked.
        """
        if not memory_ids:
            return
        now = datetime.now(timezone.utc)
        memories = await self.get_by_ids(session, memory_ids)
        for memory in memories:
            memory.last_referenced_at = now
        await session.flush()
        logger.debug(
            "memory_references_updated",
            count=len(memories),
        )

    async def delete(
        self,
        session: AsyncSession,
        memory_id: uuid.UUID,
    ) -> bool:
        """Delete a memory. Returns True if it existed."""
        memory = await self.get_by_id(session, memory_id)
        if memory is None:
            return False
        await session.delete(memory)
        await session.flush()
        return True
