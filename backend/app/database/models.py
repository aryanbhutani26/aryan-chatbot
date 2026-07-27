"""
SQLAlchemy ORM models for Project Sanju.

Four entities:
  - Conversation  — a single chat session
  - Message       — an individual message within a conversation
  - Memory        — a long-term memory extracted from conversations
  - Reflection    — a periodic summary generated from memories

Rules:
  - All primary keys are UUIDs generated at the database level.
  - Timestamps default to the current UTC time at insert.
  - Enums are stored as VARCHAR to avoid PostgreSQL type-migration pain.
  - No business logic lives here — models are pure data containers.
"""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


def _utcnow() -> datetime:
    """Return the current UTC datetime (timezone-aware)."""
    return datetime.now(timezone.utc)


# ── Enums ─────────────────────────────────────────────────────────────────────


class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"


class MemoryCategory(str, enum.Enum):
    IDENTITY = "Identity"
    PREFERENCE = "Preference"
    GOAL = "Goal"
    EMOTIONAL = "Emotional"
    RELATIONSHIP = "Relationship"
    REFLECTION = "Reflection"


# ── Models ────────────────────────────────────────────────────────────────────


class Conversation(Base):
    """
    Represents a single chat session between Sanju and Papa.

    A conversation groups related messages and stores a running
    summary that can be used as context in future sessions.
    """

    __tablename__ = "conversations"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        onupdate=_utcnow,
        nullable=False,
    )

    # Relationships
    messages: Mapped[list["Message"]] = relationship(
        "Message",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )

    def __repr__(self) -> str:
        return f"<Conversation id={self.id} title={self.title!r}>"


class Message(Base):
    """
    A single message exchanged within a conversation.

    Messages are immutable once written — they represent the
    ground truth of what was said and should never be edited.
    """

    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[MessageRole] = mapped_column(
        Enum(MessageRole, name="message_role", values_callable=lambda x: [e.value for e in x]),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        nullable=False,
    )

    # Relationships
    conversation: Mapped["Conversation"] = relationship(
        "Conversation",
        back_populates="messages",
    )

    def __repr__(self) -> str:
        return f"<Message id={self.id} role={self.role} conversation={self.conversation_id}>"


class Memory(Base):
    """
    A structured long-term memory extracted from a conversation.

    Memories persist across sessions and are retrieved semantically
    via Qdrant. The embedding_id links to the corresponding Qdrant
    vector so the two stores remain in sync.
    """

    __tablename__ = "memories"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    category: Mapped[MemoryCategory] = mapped_column(
        Enum(
            MemoryCategory,
            name="memory_category",
            values_callable=lambda x: [e.value for e in x],
        ),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    importance: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=5,
    )
    # UUID of the corresponding vector in Qdrant — set after embedding is stored.
    embedding_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        onupdate=_utcnow,
        nullable=False,
    )
    last_referenced_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    def __repr__(self) -> str:
        return (
            f"<Memory id={self.id} category={self.category} "
            f"importance={self.importance}>"
        )


class Reflection(Base):
    """
    A periodic summary generated from a batch of recent memories.

    Reflections give Papa a high-level understanding of how Sanju
    has been doing over time, beyond individual conversation turns.
    """

    __tablename__ = "reflections"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<Reflection id={self.id} generated_at={self.generated_at}>"
