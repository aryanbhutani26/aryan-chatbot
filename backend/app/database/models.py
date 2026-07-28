"""
SQLAlchemy ORM models for Project Sanju.

Five entities:
  - Conversation    — a single chat session
  - Message         — an individual message within a conversation
  - Memory          — a long-term memory extracted from conversations
  - Reflection      — a periodic summary generated from memories
  - TimelineEvent   — a significant life event extracted from conversations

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
    Float,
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


class MemoryStatus(str, enum.Enum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    ARCHIVED = "archived"


class ReflectionType(str, enum.Enum):
    SUMMARY = "summary"
    INSIGHT = "insight"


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

    # ── Emotional state tracking ─────────────────────────────────────────────
    current_emotion: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    emotion_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # ── Conversation goal ────────────────────────────────────────────────────
    conversation_goal: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    goal_determined_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # ── Message counting (for Papa's habits) ─────────────────────────────────
    message_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0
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

    # ── Emotional context ────────────────────────────────────────────────────
    emotion: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )

    # ── Confidence score ─────────────────────────────────────────────────────
    confidence: Mapped[float] = mapped_column(
        Float, nullable=False, default=0.8
    )

    # ── Memory decay ─────────────────────────────────────────────────────────
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # ── Conflict resolution ──────────────────────────────────────────────────
    status: Mapped[MemoryStatus] = mapped_column(
        Enum(
            MemoryStatus,
            name="memory_status",
            values_callable=lambda x: [e.value for e in x],
        ),
        nullable=False,
        default=MemoryStatus.ACTIVE,
        index=True,
    )
    superseded_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("memories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # ── Timestamps ───────────────────────────────────────────────────────────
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
            f"importance={self.importance} status={self.status}>"
        )


class Reflection(Base):
    """
    A periodic summary or insight generated from a batch of recent memories.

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
    reflection_type: Mapped[ReflectionType] = mapped_column(
        Enum(
            ReflectionType,
            name="reflection_type",
            values_callable=lambda x: [e.value for e in x],
        ),
        nullable=False,
        default=ReflectionType.SUMMARY,
    )
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<Reflection id={self.id} type={self.reflection_type} generated_at={self.generated_at}>"


class TimelineEvent(Base):
    """
    A significant event in Sanju's life extracted from conversations.
    Forms a timeline of relationship and life milestones.
    """

    __tablename__ = "timeline_events"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    conversation_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("conversations.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    event_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    person_involved: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )
    event_date: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    importance: Mapped[int] = mapped_column(
        Integer, nullable=False, default=5
    )
    emotion: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_utcnow,
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<TimelineEvent id={self.id} type={self.event_type} title={self.title!r}>"
