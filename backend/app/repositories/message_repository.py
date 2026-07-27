"""
Message repository.

Responsible for all database operations on the Message model.
Messages are immutable once written — there is no update method.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models import Message, MessageRole

logger = get_logger(__name__)


class MessageRepository:
    """Data access layer for messages."""

    async def create(
        self,
        session: AsyncSession,
        *,
        conversation_id: uuid.UUID,
        role: MessageRole,
        content: str,
    ) -> Message:
        """Create and persist a new message."""
        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
        )
        session.add(message)
        await session.flush()
        await session.refresh(message)
        logger.debug(
            "message_created",
            message_id=str(message.id),
            conversation_id=str(conversation_id),
            role=role.value,
        )
        return message

    async def get_by_conversation_id(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
    ) -> list[Message]:
        """Return all messages for a conversation, ordered oldest-first."""
        stmt = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def get_recent(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
        limit: int = 20,
    ) -> list[Message]:
        """
        Return the N most recent messages for a conversation.

        Returns them in chronological order (oldest first) so they
        can be fed directly into the prompt builder.
        """
        # Select the N most recent in reverse order, then flip them.
        subq = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .subquery()
        )

        # Re-select from the subquery ordered ascending.
        stmt = (
            select(Message)
            .join(subq, Message.id == subq.c.id)
            .order_by(Message.created_at.asc())
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_conversation(
        self,
        session: AsyncSession,
        conversation_id: uuid.UUID,
    ) -> int:
        """Return the total number of messages in a conversation."""
        from sqlalchemy import func

        stmt = select(func.count()).where(
            Message.conversation_id == conversation_id
        )
        result = await session.execute(stmt)
        return result.scalar_one()
