"""
Unit tests for the LLM abstraction layer — Task 4.

All HuggingFace API calls are mocked. No network requests are made.

Tests cover:
  - BaseLLM interface contract
  - HunyuanLLM.generate() happy path
  - HunyuanLLM.generate() raises LLMUnavailableError on failure
  - HunyuanLLM.stream() yields tokens
  - HunyuanLLM.stream() raises LLMUnavailableError on failure
  - Missing API key raises LLMUnavailableError
  - LLMFactory.create() returns correct implementation
  - LLMFactory.create() raises ValueError for unknown provider
"""

from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, SystemMessage

from app.core.exceptions import LLMUnavailableError
from app.llm.factory import LLMFactory
from app.llm.hunyuan import HunyuanLLM
from app.llm.interface import BaseLLM


# ── Helpers ───────────────────────────────────────────────────────────────────


def make_hunyuan_with_mock_model(response_content: str = "Hello beta.") -> tuple[HunyuanLLM, MagicMock]:
    """
    Return a HunyuanLLM with _chat_model pre-injected as a mock.

    This bypasses the real HuggingFaceEndpoint initialisation
    while exercising all the wrapping logic inside HunyuanLLM.
    """
    llm = HunyuanLLM.__new__(HunyuanLLM)
    mock_model = MagicMock()
    mock_model.ainvoke = AsyncMock(return_value=AIMessage(content=response_content))
    llm._chat_model = mock_model
    return llm, mock_model


async def async_chunk_generator(*chunks: str):
    """Yield AIMessageChunk objects for each string in chunks."""
    for chunk in chunks:
        yield AIMessageChunk(content=chunk)


# ── Interface contract ────────────────────────────────────────────────────────


class TestBaseLLMInterface:
    def test_cannot_instantiate_abstract_class(self) -> None:
        with pytest.raises(TypeError):
            BaseLLM()  # type: ignore[abstract]

    def test_hunyuan_is_subclass_of_base_llm(self) -> None:
        assert issubclass(HunyuanLLM, BaseLLM)


# ── HunyuanLLM.generate() ─────────────────────────────────────────────────────


class TestHunyuanGenerate:
    @pytest.mark.asyncio
    async def test_generate_returns_string(self) -> None:
        llm, _ = make_hunyuan_with_mock_model("I am here, beta.")

        result = await llm.generate([HumanMessage(content="Hello")])

        assert isinstance(result, str)
        assert result == "I am here, beta."

    @pytest.mark.asyncio
    async def test_generate_passes_messages(self) -> None:
        llm, mock_model = make_hunyuan_with_mock_model("OK")
        messages = [
            SystemMessage(content="You are Papa."),
            HumanMessage(content="How are you?"),
        ]

        await llm.generate(messages)

        mock_model.ainvoke.assert_called_once_with(messages)

    @pytest.mark.asyncio
    async def test_generate_raises_llm_unavailable_on_exception(self) -> None:
        llm, mock_model = make_hunyuan_with_mock_model()
        mock_model.ainvoke.side_effect = ConnectionError("API timeout")

        with pytest.raises(LLMUnavailableError, match="Hunyuan 3 failed"):
            await llm.generate([HumanMessage(content="Hello")])

    @pytest.mark.asyncio
    async def test_generate_preserves_llm_unavailable_error(self) -> None:
        """LLMUnavailableError raised inside _get_model should propagate unchanged."""
        llm = HunyuanLLM.__new__(HunyuanLLM)
        llm._chat_model = None  # force _get_model to run

        with patch.object(HunyuanLLM, "_get_model", side_effect=LLMUnavailableError("no key")):
            with pytest.raises(LLMUnavailableError, match="no key"):
                await llm.generate([HumanMessage(content="Hi")])

    @pytest.mark.asyncio
    async def test_generate_handles_list_content(self) -> None:
        """Some models return content as a list of blocks."""
        llm, mock_model = make_hunyuan_with_mock_model()
        mock_model.ainvoke.return_value = AIMessage(content=["Hello ", "beta."])

        result = await llm.generate([HumanMessage(content="Hi")])

        assert "Hello" in result
        assert "beta" in result


# ── HunyuanLLM.stream() ───────────────────────────────────────────────────────


class TestHunyuanStream:
    @pytest.mark.asyncio
    async def test_stream_yields_tokens(self) -> None:
        llm, mock_model = make_hunyuan_with_mock_model()
        mock_model.astream.return_value = async_chunk_generator("I ", "am ", "here.")

        tokens = []
        async for token in llm.stream([HumanMessage(content="Hello")]):
            tokens.append(token)

        assert tokens == ["I ", "am ", "here."]

    @pytest.mark.asyncio
    async def test_stream_skips_empty_chunks(self) -> None:
        llm, mock_model = make_hunyuan_with_mock_model()
        mock_model.astream.return_value = async_chunk_generator("Hello", "", " beta")

        tokens = []
        async for token in llm.stream([HumanMessage(content="Hi")]):
            tokens.append(token)

        assert "" not in tokens
        assert "Hello" in tokens

    @pytest.mark.asyncio
    async def test_stream_raises_llm_unavailable_on_exception(self) -> None:
        llm, mock_model = make_hunyuan_with_mock_model()

        async def failing_stream(*_):
            raise ConnectionError("stream broke")
            yield  # make it a generator

        mock_model.astream = failing_stream

        with pytest.raises(LLMUnavailableError, match="streaming failed"):
            async for _ in llm.stream([HumanMessage(content="Hi")]):
                pass


# ── Missing API key ───────────────────────────────────────────────────────────


class TestHunyuanMissingKey:
    @pytest.mark.asyncio
    async def test_missing_api_key_raises_on_generate(self) -> None:
        llm = HunyuanLLM()  # _chat_model is None

        with patch("app.llm.hunyuan.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock(
                hf_token="",
                llm_model_id="tencent/Hy3",
                llm_temperature=0.7,
            )
            with pytest.raises(LLMUnavailableError, match="HUGGINGFACE_API_KEY"):
                await llm.generate([HumanMessage(content="Hi")])


# ── LLMFactory ────────────────────────────────────────────────────────────────


class TestLLMFactory:
    def test_create_hunyuan_returns_hunyuan_instance(self) -> None:
        llm = LLMFactory.create("hunyuan")
        assert isinstance(llm, HunyuanLLM)

    def test_create_uses_default_provider_from_config(self) -> None:
        with patch("app.llm.factory.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock(llm_provider="hunyuan")
            llm = LLMFactory.create()
        assert isinstance(llm, HunyuanLLM)

    def test_create_unknown_provider_raises_value_error(self) -> None:
        with pytest.raises(ValueError, match="Unknown LLM provider"):
            LLMFactory.create("gpt-99-turbo")

    def test_create_is_case_insensitive(self) -> None:
        llm = LLMFactory.create("HUNYUAN")
        assert isinstance(llm, HunyuanLLM)

    def test_available_providers_includes_hunyuan(self) -> None:
        providers = LLMFactory.available_providers()
        assert "hunyuan" in providers

    def test_each_create_call_returns_new_instance(self) -> None:
        llm1 = LLMFactory.create("hunyuan")
        llm2 = LLMFactory.create("hunyuan")
        assert llm1 is not llm2
