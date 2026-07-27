"""
Tencent Hunyuan 3 LLM implementation.

Wraps langchain_huggingface.ChatHuggingFace + HuggingFaceEndpoint
to provide the BaseLLM interface for the rest of the application.

The model is initialised lazily on first use so startup is fast
even when the HuggingFace API is slow to respond.
"""

from collections.abc import AsyncIterator

from langchain_core.messages import AIMessage, BaseMessage
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint

from app.core.config import get_settings
from app.core.exceptions import LLMUnavailableError
from app.core.logging import get_logger
from app.llm.interface import BaseLLM

logger = get_logger(__name__)


class HunyuanLLM(BaseLLM):
    """
    LLM implementation backed by Tencent Hunyuan 3 via Hugging Face
    Inference API.

    Initialization is lazy — the actual HuggingFace client is not
    created until the first generate() or stream() call.
    """

    def __init__(self) -> None:
        self._chat_model: ChatHuggingFace | None = None

    def _get_model(self) -> ChatHuggingFace:
        """
        Return the ChatHuggingFace instance, creating it on first call.

        Separating construction from __init__ keeps object creation
        cheap and makes unit testing straightforward — tests can
        replace _chat_model directly without touching the real API.
        """
        if self._chat_model is None:
            settings = get_settings()
            token = settings.hf_token

            if not token:
                raise LLMUnavailableError(
                    "HUGGINGFACE_API_KEY is not set. "
                    "Add it to .env before using the LLM."
                )

            logger.info(
                "llm_initializing",
                model=settings.llm_model_id,
                provider="huggingface",
            )

            endpoint = HuggingFaceEndpoint(
                model=settings.llm_model_id,
                huggingfacehub_api_token=token,
                temperature=settings.llm_temperature,
                max_new_tokens=1024,
                do_sample=True,
                streaming=True,
                timeout=120,
            )
            self._chat_model = ChatHuggingFace(llm=endpoint)

        return self._chat_model

    async def generate(self, messages: list[BaseMessage]) -> str:
        """
        Generate a complete response.

        Uses ainvoke() for a true async call that does not block
        the event loop while waiting for the API.
        """
        try:
            model = self._get_model()
            logger.info("llm_generate_start", message_count=len(messages))
            response: AIMessage = await model.ainvoke(messages)
            content = response.content
            if isinstance(content, list):
                # Some models return a list of content blocks
                content = " ".join(
                    block if isinstance(block, str) else str(block)
                    for block in content
                )
            logger.info("llm_generate_complete", response_length=len(str(content)))
            return str(content)
        except LLMUnavailableError:
            raise
        except Exception as exc:
            logger.error(
                "llm_generate_failed",
                error=str(exc),
                error_type=type(exc).__name__,
            )
            raise LLMUnavailableError(
                f"Hunyuan 3 failed to generate a response: {exc}"
            ) from exc

    async def stream(self, messages: list[BaseMessage]) -> AsyncIterator[str]:
        """
        Stream response tokens one by one.

        Uses astream() which yields AIMessageChunk objects.
        We extract the string content from each chunk.
        """
        try:
            model = self._get_model()
            logger.info("llm_stream_start", message_count=len(messages))

            async for chunk in model.astream(messages):
                content = chunk.content
                if isinstance(content, list):
                    content = "".join(
                        block if isinstance(block, str) else ""
                        for block in content
                    )
                if content:
                    yield str(content)

            logger.info("llm_stream_complete")
        except LLMUnavailableError:
            raise
        except Exception as exc:
            logger.error(
                "llm_stream_failed",
                error=str(exc),
                error_type=type(exc).__name__,
            )
            raise LLMUnavailableError(
                f"Hunyuan 3 streaming failed: {exc}"
            ) from exc
