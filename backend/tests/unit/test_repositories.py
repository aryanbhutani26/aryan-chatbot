"""
Unit tests for all four repositories — Task 3.

These tests use AsyncMock to simulate SQLAlchemy AsyncSession
behaviour without requiring a live database connection.

Strategy:
  - session.execute() returns a mock with .scalar_one_or_none(),
    .scalar_one(), and .scalars().all() configured per test.
  - session.add(), session.flush(), session.refresh(), session.delete()
    are all mocked as no-ops.
  - We verify that repositories call the correct session methods
    and return the expected model instances.
"""

import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.database.models import (
    Conversation,
    Memory,
    MemoryCategory,
    Message,
    MessageRole,
    Reflection,
)
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.memory_repository import MemoryRepository
from app.repositories.message_repository import MessageRepository
from app.repositories.reflection_repository import ReflectionRepository


# ── Helpers ───────────────────────────────────────────────────────────────────


def make_session() -> AsyncMock:
    """Return a fully mocked AsyncSession."""
    session = AsyncMock()
    session.add = MagicMock()          # synchronous
    session.delete = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    return session


def make_execute_result(scalar=None, scalars=None, scalar_one=None):
    """
    Return a mock result object that simulates SQLAlchemy's execute() return.

    Args:
        scalar:     value returned by .scalar_one_or_none()
        scalars:    list returned by .scalars().all()
        scalar_one: value returned by .scalar_one()
    """
    result = MagicMock()
    result.scalar_one_or_none.return_value = scalar
    result.scalar_one.return_value = scalar_one if scalar_one is not None else 0

    scalars_mock = MagicMock()
    scalars_mock.all.return_value = scalars or []
    result.scalars.return_value = scalars_mock

    return result


# ── ConversationRepository ────────────────────────────────────────────────────


class TestConversationRepository:
    repo = ConversationRepository()

    @pytest.mark.asyncio
    async def test_create_returns_conversation(self) -> None:
        session = make_session()

        async def fake_refresh(obj, *a, **kw):
            obj.id = uuid.uuid4()

        session.refresh.side_effect = fake_refresh

        result = await self.repo.create(session, title="First chat")

        session.add.assert_called_once()
        session.flush.assert_called_once()
        assert isinstance(result, Conversation)
        assert result.title == "First chat"

    @pytest.mark.asyncio
    async def test_get_by_id_found(self) -> None:
        session = make_session()
        conv = Conversation(id=uuid.uuid4(), title="Test")
        session.execute.return_value = make_execute_result(scalar=conv)

        result = await self.repo.get_by_id(session, conv.id)

        assert result is conv

    @pytest.mark.asyncio
    async def test_get_by_id_not_found(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar=None)

        result = await self.repo.get_by_id(session, uuid.uuid4())

        assert result is None

    @pytest.mark.asyncio
    async def test_list_all_returns_list(self) -> None:
        session = make_session()
        convs = [Conversation(title=f"Chat {i}") for i in range(3)]
        session.execute.return_value = make_execute_result(scalars=convs)

        result = await self.repo.list_all(session)

        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_update_summary_found(self) -> None:
        session = make_session()
        conv = Conversation(id=uuid.uuid4(), title="Test", summary="old")
        session.execute.return_value = make_execute_result(scalar=conv)

        result = await self.repo.update_summary(session, conv.id, "new summary")

        assert result is not None
        assert result.summary == "new summary"
        session.flush.assert_called()

    @pytest.mark.asyncio
    async def test_update_summary_not_found(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar=None)

        result = await self.repo.update_summary(session, uuid.uuid4(), "x")

        assert result is None

    @pytest.mark.asyncio
    async def test_delete_found_returns_true(self) -> None:
        session = make_session()
        conv = Conversation(id=uuid.uuid4())
        session.execute.return_value = make_execute_result(scalar=conv)

        result = await self.repo.delete(session, conv.id)

        assert result is True
        session.delete.assert_called_once_with(conv)

    @pytest.mark.asyncio
    async def test_delete_not_found_returns_false(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar=None)

        result = await self.repo.delete(session, uuid.uuid4())

        assert result is False


# ── MessageRepository ─────────────────────────────────────────────────────────


class TestMessageRepository:
    repo = MessageRepository()

    @pytest.mark.asyncio
    async def test_create_user_message(self) -> None:
        session = make_session()

        async def fake_refresh(obj, *a, **kw):
            obj.id = uuid.uuid4()

        session.refresh.side_effect = fake_refresh
        conv_id = uuid.uuid4()

        result = await self.repo.create(
            session,
            conversation_id=conv_id,
            role=MessageRole.USER,
            content="Hello Papa",
        )

        assert isinstance(result, Message)
        assert result.role == MessageRole.USER
        assert result.content == "Hello Papa"
        assert result.conversation_id == conv_id

    @pytest.mark.asyncio
    async def test_create_assistant_message(self) -> None:
        session = make_session()

        async def fake_refresh(obj, *a, **kw):
            obj.id = uuid.uuid4()

        session.refresh.side_effect = fake_refresh

        result = await self.repo.create(
            session,
            conversation_id=uuid.uuid4(),
            role=MessageRole.ASSISTANT,
            content="I'm here, beta.",
        )

        assert result.role == MessageRole.ASSISTANT

    @pytest.mark.asyncio
    async def test_get_by_conversation_id(self) -> None:
        session = make_session()
        conv_id = uuid.uuid4()
        msgs = [
            Message(conversation_id=conv_id, role=MessageRole.USER, content=f"msg {i}")
            for i in range(5)
        ]
        session.execute.return_value = make_execute_result(scalars=msgs)

        result = await self.repo.get_by_conversation_id(session, conv_id)

        assert len(result) == 5

    @pytest.mark.asyncio
    async def test_get_recent_returns_limited_messages(self) -> None:
        session = make_session()
        conv_id = uuid.uuid4()
        msgs = [
            Message(conversation_id=conv_id, role=MessageRole.USER, content=f"msg {i}")
            for i in range(3)
        ]
        session.execute.return_value = make_execute_result(scalars=msgs)

        result = await self.repo.get_recent(session, conv_id, limit=3)

        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_count_by_conversation(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar_one=7)

        count = await self.repo.count_by_conversation(session, uuid.uuid4())

        assert count == 7


# ── MemoryRepository ──────────────────────────────────────────────────────────


class TestMemoryRepository:
    repo = MemoryRepository()

    @pytest.mark.asyncio
    async def test_create_memory(self) -> None:
        session = make_session()

        async def fake_refresh(obj, *a, **kw):
            obj.id = uuid.uuid4()

        session.refresh.side_effect = fake_refresh

        result = await self.repo.create(
            session,
            category=MemoryCategory.IDENTITY,
            content="Sanju loves cricket",
            importance=8,
        )

        assert isinstance(result, Memory)
        assert result.category == MemoryCategory.IDENTITY
        assert result.importance == 8

    @pytest.mark.asyncio
    async def test_get_by_id_found(self) -> None:
        session = make_session()
        mem = Memory(id=uuid.uuid4(), category=MemoryCategory.GOAL, content="x", importance=5)
        session.execute.return_value = make_execute_result(scalar=mem)

        result = await self.repo.get_by_id(session, mem.id)
        assert result is mem

    @pytest.mark.asyncio
    async def test_get_all_returns_list(self) -> None:
        session = make_session()
        mems = [
            Memory(category=MemoryCategory.PREFERENCE, content=f"pref {i}", importance=i)
            for i in range(4)
        ]
        session.execute.return_value = make_execute_result(scalars=mems)

        result = await self.repo.get_all(session)
        assert len(result) == 4

    @pytest.mark.asyncio
    async def test_get_by_category(self) -> None:
        session = make_session()
        mems = [Memory(category=MemoryCategory.EMOTIONAL, content="sad day", importance=9)]
        session.execute.return_value = make_execute_result(scalars=mems)

        result = await self.repo.get_by_category(session, MemoryCategory.EMOTIONAL)
        assert len(result) == 1

    @pytest.mark.asyncio
    async def test_get_by_embedding_id(self) -> None:
        session = make_session()
        emb_id = uuid.uuid4()
        mem = Memory(embedding_id=emb_id, category=MemoryCategory.IDENTITY, content="x", importance=5)
        session.execute.return_value = make_execute_result(scalar=mem)

        result = await self.repo.get_by_embedding_id(session, emb_id)
        assert result is mem

    @pytest.mark.asyncio
    async def test_get_by_ids_empty_list(self) -> None:
        session = make_session()
        result = await self.repo.get_by_ids(session, [])
        assert result == []
        session.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_content(self) -> None:
        session = make_session()
        mem = Memory(
            id=uuid.uuid4(),
            category=MemoryCategory.IDENTITY,
            content="old",
            importance=5,
        )
        session.execute.return_value = make_execute_result(scalar=mem)

        result = await self.repo.update(session, mem.id, content="new content")

        assert result is not None
        assert result.content == "new content"

    @pytest.mark.asyncio
    async def test_update_not_found_returns_none(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar=None)

        result = await self.repo.update(session, uuid.uuid4(), content="x")
        assert result is None

    @pytest.mark.asyncio
    async def test_update_last_referenced_empty_list(self) -> None:
        session = make_session()
        # Should return without calling execute
        await self.repo.update_last_referenced(session, [])
        session.execute.assert_not_called()

    @pytest.mark.asyncio
    async def test_update_last_referenced_updates_timestamps(self) -> None:
        session = make_session()
        mem_ids = [uuid.uuid4(), uuid.uuid4()]
        mems = [
            Memory(id=mid, category=MemoryCategory.IDENTITY, content="x", importance=5)
            for mid in mem_ids
        ]
        session.execute.return_value = make_execute_result(scalars=mems)

        await self.repo.update_last_referenced(session, mem_ids)

        for mem in mems:
            assert mem.last_referenced_at is not None

    @pytest.mark.asyncio
    async def test_delete_found(self) -> None:
        session = make_session()
        mem = Memory(id=uuid.uuid4(), category=MemoryCategory.GOAL, content="x", importance=5)
        session.execute.return_value = make_execute_result(scalar=mem)

        result = await self.repo.delete(session, mem.id)
        assert result is True

    @pytest.mark.asyncio
    async def test_delete_not_found(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar=None)

        result = await self.repo.delete(session, uuid.uuid4())
        assert result is False


# ── ReflectionRepository ──────────────────────────────────────────────────────


class TestReflectionRepository:
    repo = ReflectionRepository()

    @pytest.mark.asyncio
    async def test_create_reflection(self) -> None:
        session = make_session()

        async def fake_refresh(obj, *a, **kw):
            obj.id = uuid.uuid4()

        session.refresh.side_effect = fake_refresh

        result = await self.repo.create(session, summary="Sanju has been hopeful.")

        assert isinstance(result, Reflection)
        assert "hopeful" in result.summary

    @pytest.mark.asyncio
    async def test_get_all_returns_list(self) -> None:
        session = make_session()
        refs = [Reflection(summary=f"Reflection {i}") for i in range(3)]
        session.execute.return_value = make_execute_result(scalars=refs)

        result = await self.repo.get_all(session)
        assert len(result) == 3

    @pytest.mark.asyncio
    async def test_get_latest_found(self) -> None:
        session = make_session()
        ref = Reflection(summary="Most recent reflection.")
        session.execute.return_value = make_execute_result(scalar=ref)

        result = await self.repo.get_latest(session)
        assert result is ref

    @pytest.mark.asyncio
    async def test_get_latest_none(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar=None)

        result = await self.repo.get_latest(session)
        assert result is None

    @pytest.mark.asyncio
    async def test_count_returns_integer(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar_one=12)

        count = await self.repo.count(session)
        assert count == 12

    @pytest.mark.asyncio
    async def test_count_zero_when_empty(self) -> None:
        session = make_session()
        session.execute.return_value = make_execute_result(scalar_one=0)

        count = await self.repo.count(session)
        assert count == 0
