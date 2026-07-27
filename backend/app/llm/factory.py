"""
LLM factory.

The factory is the single place in the application that knows
which concrete LLM class maps to which provider name.

Usage:
    llm = LLMFactory.create()          # uses LLM_PROVIDER from config
    llm = LLMFactory.create("hunyuan") # explicit provider

Adding a new provider only requires:
  1. Creating a new class that extends BaseLLM.
  2. Registering it in _REGISTRY below.
"""

from app.core.config import get_settings
from app.core.logging import get_logger
from app.llm.interface import BaseLLM

logger = get_logger(__name__)

# Registry maps provider name → callable that returns a BaseLLM instance.
# Using a lambda defers the import until the provider is actually requested.
_REGISTRY: dict[str, type] = {}


def _build_registry() -> dict[str, type]:
    from app.llm.hunyuan import HunyuanLLM

    return {
        "hunyuan": HunyuanLLM,
    }


class LLMFactory:
    """Creates LLM instances by provider name."""

    @staticmethod
    def create(provider: str | None = None) -> BaseLLM:
        """
        Return an LLM instance for the given provider.

        Args:
            provider: Provider name (e.g. "hunyuan").
                      Defaults to LLM_PROVIDER from settings.

        Returns:
            A fresh BaseLLM instance.

        Raises:
            ValueError: If the provider name is not registered.
        """
        registry = _build_registry()

        if provider is None:
            provider = get_settings().llm_provider

        provider = provider.lower().strip()

        if provider not in registry:
            available = ", ".join(sorted(registry.keys()))
            raise ValueError(
                f"Unknown LLM provider '{provider}'. "
                f"Available providers: {available}"
            )

        llm_class = registry[provider]
        logger.debug("llm_factory_create", provider=provider, cls=llm_class.__name__)
        return llm_class()

    @staticmethod
    def available_providers() -> list[str]:
        """Return the list of registered provider names."""
        return sorted(_build_registry().keys())
