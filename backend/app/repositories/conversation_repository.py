"""
Conversation repository.

Responsible for all database operations on the Conversation model.
No business logic lives here — only reads and writes.

Every method receives an AsyncSession injected by the caller;
the repository never opens its own session.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.logging import get_logger
from app.database.models import Conversation

logger = get_logger(__name__)


class ConversationRepository:
    """Data access layer for conversations."""

    async def create(
        self,
        session: AsyncSession,
        *,
        title: str | None = None,
        summary: str | None = None,
    ) -> Conversation:
        """Create and persist a new conversation."""
        conversation = Conversation(title=title, summary=summary)
        session.add(conversation)
        await session.flush()
        await session.refresh(conversation)
        logger.debug("conversation_created", conversation_id=str(conversation.id))
        return conversation

    async def get_by_id(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
        *,
        load_messages: bool = False,
    ) -> Conversation | None:
        """
        Return a conversation by its primary key.

        Args:
            load_messages: If True, eagerly load the messages relationship.
        """
        stmt = select(Conversation).where(Conversation.id == conversation_id)

        if load_messages:
            stmt = stmt.options(selectinload(Conversation.messages))

        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_all(
        self,
        session: AsyncSession,
        *,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Conversation]:
        """Return all conversations ordered by most recent activity first."""
        stmt = (
            select(Conversation)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def update_summary(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
        summary: str,
    ) -> Conversation | None:
        """Update the summary field of a conversation."""
        conversation = await self.get_by_id(session, conversation_id)
        if conversation is None:
            return None
        conversation.summary = summary
        conversation.updated_at = datetime.now(timezone.utc)
        await session.flush()
        await session.refresh(conversation)
        return conversation

    async def update_title(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
        title: str,
    ) -> Conversation | None:
        """Update the title field of a conversation."""
        conversation = await self.get_by_id(session, conversation_id)
        if conversation is None:
            return None
        conversation.title = title
        conversation.updated_at = datetime.now(timezone.utc)
        await session.flush()
        await session.refresh(conversation)
        return conversation

    async def update_emotion(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
        emotion: str,
    ) -> None:
        """Update the current emotion and its timestamp."""
        now = datetime.now(timezone.utc)
        stmt = (
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(current_emotion=emotion, emotion_updated_at=now)
        )
        await session.execute(stmt)
        await session.flush()

    async def update_goal(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
        goal: str,
    ) -> None:
        """Update the conversation goal and its timestamp."""
        now = datetime.now(timezone.utc)
        stmt = (
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(conversation_goal=goal, goal_determined_at=now)
        )
        await session.execute(stmt)
        await session.flush()

    async def increment_message_count(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
    ) -> int:
        """
        Increment the message count and return the new value.
        """
        conversation = await self.get_by_id(session, conversation_id)
        if conversation is None:
            return 0
        conversation.message_count = (conversation.message_count or 0) + 1
        conversation.updated_at = datetime.now(timezone.utc)
        await session.flush()
        await session.refresh(conversation)
        return conversation.message_count

    async def touch(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
    ) -> None:
        """Update updated_at to now (called after a new message is added)."""
        conversation = await self.get_by_id(session, conversation_id)
        if conversation:
            conversation.updated_at = datetime.now(timezone.utc)
            await session.flush()

    async def count(self, session: AsyncSession) -> int:
        """Return the total number of conversations."""
        stmt = select(func.count()).select_from(Conversation)
        result = await session.execute(stmt)
        return result.scalar_one() or 0

    async def delete(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
    ) -> bool:
        """
        Delete a conversation and all its messages (via cascade).

        Returns True if the conversation existed and was deleted,
        False if it was not found.
        """
        conversation = await self.get_by_id(session, conversation_id)
        if conversation is None:
            return False
        await session.delete(conversation)
        await session.flush()
        logger.debug("conversation_deleted", conversation_id=str(conversation_id))
        return True
