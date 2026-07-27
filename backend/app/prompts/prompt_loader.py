"""
Prompt template loader.

Reads Markdown files from the prompts directory and caches them
in memory after the first load. Supports variable interpolation
via Python's str.format_map(), which means templates use
{variable_name} placeholders.

Design decisions:
  - In-memory cache keyed by template name.
  - Cache is populated lazily on first access.
  - The cache can be cleared (useful in tests).
  - PromptNotFoundError is raised with a helpful message so
    missing templates are caught early.
  - The prompts directory is resolved from settings so it can be
    overridden in tests without touching the filesystem.
"""

from pathlib import Path

from app.core.config import get_settings
from app.core.exceptions import PromptNotFoundError
from app.core.logging import get_logger

logger = get_logger(__name__)

# Module-level in-memory cache: template_name → raw content string
_cache: dict[str, str] = {}


class PromptLoader:
    """
    Loads and caches prompt templates from Markdown files.

    All templates live in app/prompts/*.md.
    Template names are the filename without the .md extension.

    Usage:
        raw = PromptLoader.load("system_prompt")
        rendered = PromptLoader.render("conversation_prompt", {
            "character_profile": "...",
            "retrieved_memories": "...",
            "reflection_summary": "...",
            "conversation_history": "...",
            "user_message": "...",
        })
    """

    @staticmethod
    def _prompts_dir() -> Path:
        """Return the resolved prompts directory path."""
        return Path(get_settings().prompts_dir)

    @staticmethod
    def load(template_name: str) -> str:
        """
        Return the raw content of a prompt template.

        Reads from disk on first call; returns cached content
        on subsequent calls without any I/O.

        Args:
            template_name: Filename without the .md extension.
                           e.g. "system_prompt", "conversation_prompt"

        Returns:
            Raw Markdown string.

        Raises:
            PromptNotFoundError: If the .md file does not exist.
        """
        if template_name in _cache:
            logger.debug("prompt_cache_hit", template=template_name)
            return _cache[template_name]

        prompts_dir = PromptLoader._prompts_dir()
        template_path = prompts_dir / f"{template_name}.md"

        if not template_path.exists():
            raise PromptNotFoundError(
                f"Prompt template '{template_name}' not found. "
                f"Expected file: {template_path}"
            )

        content = template_path.read_text(encoding="utf-8")
        _cache[template_name] = content

        logger.debug(
            "prompt_loaded",
            template=template_name,
            path=str(template_path),
            size=len(content),
        )
        return content

    @staticmethod
    def render(template_name: str, variables: dict[str, str]) -> str:
        """
        Load a template and interpolate variables into it.

        Uses str.format_map() so {variable_name} in the template
        is replaced with the corresponding value from variables.
        Unknown keys in the template that are not provided will
        raise a KeyError — this is intentional to catch mistakes early.

        Args:
            template_name: Template to load.
            variables: Dict of variable_name → value substitutions.

        Returns:
            Rendered string with all placeholders replaced.

        Raises:
            PromptNotFoundError: If the template file is missing.
            KeyError: If a required placeholder is not in variables.
        """
        raw = PromptLoader.load(template_name)
        try:
            return raw.format_map(variables)
        except KeyError as exc:
            raise KeyError(
                f"Missing variable {exc} required by prompt template '{template_name}'. "
                f"Provided keys: {list(variables.keys())}"
            ) from exc

    @staticmethod
    def clear_cache() -> None:
        """
        Clear the in-memory prompt cache.

        Useful in tests to ensure fresh reads from disk.
        """
        _cache.clear()
        logger.debug("prompt_cache_cleared")

    @staticmethod
    def preload_all() -> None:
        """
        Eagerly load all prompt templates into the cache.

        Called during application startup so the first conversation
        turn doesn't pay the file I/O cost.
        """
        prompts_dir = PromptLoader._prompts_dir()
        if not prompts_dir.exists():
            logger.warning(
                "prompts_dir_missing",
                path=str(prompts_dir),
            )
            return

        for path in prompts_dir.glob("*.md"):
            template_name = path.stem
            if template_name not in _cache:
                PromptLoader.load(template_name)

        logger.info("prompts_preloaded", count=len(_cache))
