"""
Unit tests for database models — Task 2.

These tests verify the model definitions, enum values, and
table structure without requiring a live database connection.
"""

import uuid
from datetime import datetime, timezone

import pytest

from app.database.base import Base
from app.database.models import (
    Conversation,
    Memory,
    MemoryCategory,
    Message,
    MessageRole,
    Reflection,
)


class TestEnumValues:
    def test_message_role_user(self) -> None:
        assert MessageRole.USER.value == "user"

    def test_message_role_assistant(self) -> None:
        assert MessageRole.ASSISTANT.value == "assistant"

    def test_memory_categories(self) -> None:
        expected = {"Identity", "Preference", "Goal", "Emotional", "Relationship", "Reflection"}
        actual = {e.value for e in MemoryCategory}
        assert actual == expected


class TestTableRegistration:
    def test_all_four_tables_registered(self) -> None:
        tables = set(Base.metadata.tables.keys())
        assert {"conversations", "messages", "memories", "reflections"}.issubset(tables)

    def test_conversations_columns(self) -> None:
        table = Base.metadata.tables["conversations"]
        columns = {c.name for c in table.columns}
        assert {"id", "title", "summary", "created_at", "updated_at"}.issubset(columns)

    def test_messages_columns(self) -> None:
        table = Base.metadata.tables["messages"]
        columns = {c.name for c in table.columns}
        assert {"id", "conversation_id", "role", "content", "created_at"}.issubset(columns)

    def test_memories_columns(self) -> None:
        table = Base.metadata.tables["memories"]
        columns = {c.name for c in table.columns}
        assert {
            "id", "category", "content", "importance",
            "embedding_id", "created_at", "updated_at", "last_referenced_at"
        }.issubset(columns)

    def test_reflections_columns(self) -> None:
        table = Base.metadata.tables["reflections"]
        columns = {c.name for c in table.columns}
        assert {"id", "summary", "generated_at"}.issubset(columns)


class TestModelInstantiation:
    """Verify models can be instantiated without a database connection."""

    def test_conversation_instantiation(self) -> None:
        conv = Conversation(title="Test", summary="A test conversation")
        assert conv.title == "Test"
        assert conv.summary == "A test conversation"

    def test_message_instantiation(self) -> None:
        conv_id = uuid.uuid4()
        msg = Message(
            conversation_id=conv_id,
            role=MessageRole.USER,
            content="Hello Papa",
        )
        assert msg.role == MessageRole.USER
        assert msg.content == "Hello Papa"

    def test_memory_instantiation(self) -> None:
        mem = Memory(
            category=MemoryCategory.IDENTITY,
            content="Sanju loves cricket",
            importance=8,
        )
        assert mem.category == MemoryCategory.IDENTITY
        assert mem.importance == 8

    def test_reflection_instantiation(self) -> None:
        ref = Reflection(summary="Sanju has been feeling hopeful lately.")
        assert "hopeful" in ref.summary

    def test_memory_importance_default(self) -> None:
        mem = Memory(
            category=MemoryCategory.PREFERENCE,
            content="Likes chai",
        )
        # Default is set at the column level — verify it's defined
        col = Base.metadata.tables["memories"].c["importance"]
        assert col.default is not None


class TestForeignKey:
    def test_messages_fk_to_conversations(self) -> None:
        table = Base.metadata.tables["messages"]
        fk_cols = {fk.column.table.name for fk in table.foreign_keys}
        assert "conversations" in fk_cols
