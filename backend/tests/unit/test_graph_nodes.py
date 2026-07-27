"""
Unit tests for individual LangGraph nodes — Tasks 6-8.

Each node is tested in isolation with a fully mocked state dict
and mocked dependencies. No database, Qdrant, or LLM calls.
"""

import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.graph.nodes.build_prompt import build_prompt
from app.graph.nodes.check_reflection import check_reflection
from app.graph.nodes.extract_memories import extract_memories
from app.graph.nodes.generate_response import generate_response
from app.graph.nodes.load_conversation import load_conversation
from app.graph.nodes.persist_memories import persist_memories
from app.graph.nodes.retrieve_memories import retrieve_memories


# ── load_conversation ─────────────────────────────────────────────────────────


class TestLoadConversationNode:
    @pytest.mark.asyncio
    @patch("app.graph.nodes.load_conversation.get_session_factory")
    @patch("app.graph.nodes.load_conversation.MessageRepository")
    async def test_returns_conversation_history(
        self, mock_repo_class, mock_get_session
    ) -> None:
        # Build a proper async context manager mock for the session
        mock_session = AsyncMock()
        mock_cm = AsyncMock()
        mock_cm.__aenter__.return_value = mock_session
        mock_cm.__aexit__.return_value = None
        mock_get_session.return_value = lambda: mock_cm

        # get_recent must be AsyncMock so `await` works
        mock_repo = MagicMock()
        mock_repo.get_recent = AsyncMock(return_value=[
            MagicMock(role=MagicMock(value="user"), content="Hello"),
            MagicMock(role=MagicMock(value="assistant"), content="Hi beta"),
        ])
        mock_repo_class.return_value = mock_repo

        state = {"conversation_id": uuid.uuid4()}
        result = await load_conversation(state)

        assert "conversation_history" in result
        assert len(result["conversation_history"]) == 2
        assert result["conversation_history"][0]["role"] == "user"
        assert result["conversation_history"][1]["content"] == "Hi beta"

    @pytest.mark.asyncio
    @patch("app.graph.nodes.load_conversation.get_session_factory")
    @patch("app.graph.nodes.load_conversation.MessageRepository")
    async def test_no_conversation_id_returns_empty(
        self, mock_repo_class, mock_get_session
    ) -> None:
        state = {"conversation_id": None}
        result = await load_conversation(state)

        assert result["conversation_history"] == []
        mock_repo_class.assert_not_called()


# ── retrieve_memories ─────────────────────────────────────────────────────────


class TestRetrieveMemoriesNode:
    @pytest.mark.asyncio
    @patch("app.graph.nodes.retrieve_memories.create_qdrant_client", return_value=None)
    async def test_no_qdrant_returns_empty(self, _mock) -> None:
        state = {"user_message": "How are you?"}
        result = await retrieve_memories(state)
        assert result["retrieved_memories"] == []

    @pytest.mark.asyncio
    async def test_no_user_message_returns_empty(self) -> None:
        state = {"user_message": ""}
        result = await retrieve_memories(state)
        assert result["retrieved_memories"] == []


# ── build_prompt ──────────────────────────────────────────────────────────────


class TestBuildPromptNode:
    @pytest.mark.asyncio
    @patch("app.graph.nodes.build_prompt.PromptLoader")
    async def test_renders_conversation_prompt(self, mock_loader) -> None:
        mock_loader.load.return_value = "System Profile"
        mock_loader.render.return_value = "Final Rendered Prompt"

        state = {
            "retrieved_memories": [],
            "reflection_summary": "Some reflection",
            "conversation_history": [{"role": "user", "content": "Hello"}],
            "user_message": "Hello Papa!",
        }

        result = await build_prompt(state)

        assert result["system_prompt"] == "System Profile"
        assert result["final_prompt"] == "Final Rendered Prompt"
        mock_loader.render.assert_called_once()

    @pytest.mark.asyncio
    @patch("app.graph.nodes.build_prompt.PromptLoader")
    async def test_empty_memories_uses_placeholder(self, mock_loader) -> None:
        mock_loader.load.return_value = "Profile"
        mock_loader.render.return_value = "Prompt"

        state = {
            "retrieved_memories": [],
            "reflection_summary": None,
            "conversation_history": [],
            "user_message": "Hi",
        }

        result = await build_prompt(state)
        assert "final_prompt" in result

        # Check render was called with the no-memories placeholder
        call_kwargs = mock_loader.render.call_args[0][1]
        assert "No relevant past memories" in call_kwargs["retrieved_memories"]


# ── generate_response ─────────────────────────────────────────────────────────


class TestGenerateResponseNode:
    @pytest.mark.asyncio
    @patch("app.graph.nodes.generate_response.LLMFactory")
    async def test_returns_llm_response(self, mock_factory) -> None:
        mock_llm = MagicMock()
        mock_llm.generate = AsyncMock(return_value="I'm here, beta.")
        mock_factory.create.return_value = mock_llm

        state = {
            "system_prompt": "You are Papa.",
            "final_prompt": "Sanju says: How are you?",
        }

        result = await generate_response(state)
        assert result["assistant_response"] == "I'm here, beta."

    @pytest.mark.asyncio
    @patch("app.graph.nodes.generate_response.LLMFactory")
    async def test_llm_unavailable_returns_fallback(self, mock_factory) -> None:
        from app.core.exceptions import LLMUnavailableError

        mock_llm = MagicMock()
        mock_llm.generate = AsyncMock(side_effect=LLMUnavailableError("down"))
        mock_factory.create.return_value = mock_llm

        state = {"system_prompt": "...", "final_prompt": "..."}
        result = await generate_response(state)

        assert "assistant_response" in result
        assert len(result["assistant_response"]) > 0
        assert "trouble" in result["assistant_response"].lower()


# ── extract_memories ──────────────────────────────────────────────────────────


class TestExtractMemoriesNode:
    @pytest.mark.asyncio
    @patch("app.graph.nodes.extract_memories.LLMFactory")
    @patch("app.graph.nodes.extract_memories.MemoryExtractor")
    @patch("app.graph.nodes.extract_memories.MemoryScorer")
    async def test_extracts_and_scores(
        self, mock_scorer, mock_extractor_class, mock_factory
    ) -> None:
        mock_llm = MagicMock()
        mock_factory.create.return_value = mock_llm

        mock_extractor = MagicMock()
        mock_extractor.extract = AsyncMock(
            return_value=[{"category": "Goal", "content": "Wants to play guitar", "importance": 6}]
        )
        mock_extractor_class.return_value = mock_extractor
        mock_scorer.score.return_value = 7

        state = {
            "user_message": "I want to learn guitar.",
            "assistant_response": "That's wonderful!",
        }

        result = await extract_memories(state)

        assert len(result["new_memories"]) == 1
        assert result["new_memories"][0]["importance"] == 7

    @pytest.mark.asyncio
    async def test_no_user_message_returns_empty(self) -> None:
        state = {"user_message": "", "assistant_response": "..."}
        result = await extract_memories(state)
        assert result["new_memories"] == []


# ── persist_memories ──────────────────────────────────────────────────────────


class TestPersistMemoriesNode:
    @pytest.mark.asyncio
    @patch("app.graph.nodes.persist_memories.create_qdrant_client", return_value=None)
    async def test_no_qdrant_skips_gracefully(self, _mock) -> None:
        state = {"new_memories": [{"category": "Goal", "content": "x", "importance": 5}]}
        result = await persist_memories(state)
        assert result == {}

    @pytest.mark.asyncio
    async def test_empty_memories_is_noop(self) -> None:
        state = {"new_memories": []}
        result = await persist_memories(state)
        assert result == {}


# ── check_reflection ──────────────────────────────────────────────────────────


class TestCheckReflectionNode:
    def test_returns_generate_reflection(self) -> None:
        result = check_reflection({})
        assert result == "generate_reflection"
