"""
Abstract LLM interface.

All language model implementations must conform to this contract.
The rest of the application (graph nodes, memory extractor, etc.)
depends only on BaseLLM — never on a specific provider.

This makes it possible to swap Hunyuan for any other model
without touching anything outside the llm/ module.
"""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from langchain_core.messages import BaseMessage


class BaseLLM(ABC):
    """
    Abstract base for all language model providers.

    Implementors must provide:
      - generate()  — full response as a single string
      - stream()    — token-by-token async generator
    """

    @abstractmethod
    async def generate(self, messages: list[BaseMessage]) -> str:
        """
        Generate a complete response for the given message history.

        Args:
            messages: Ordered list of BaseMessage (SystemMessage,
                      HumanMessage, AIMessage) representing the
                      conversation so far.

        Returns:
            The model's complete response as a plain string.

        Raises:
            LLMUnavailableError: If the provider cannot be reached
                                 or returns an unexpected error.
        """
        ...

    @abstractmethod
    async def stream(self, messages: list[BaseMessage]) -> AsyncIterator[str]:
        """
        Stream a response token by token.

        Args:
            messages: Ordered list of BaseMessage.

        Yields:
            Individual string tokens as they are generated.

        Raises:
            LLMUnavailableError: If the provider cannot be reached.
        """
        ...
