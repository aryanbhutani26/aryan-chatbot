"""
Unit tests for PromptLoader — Task 5.

Tests cover:
  - Loading an existing template from disk
  - In-memory caching (second call doesn't read from disk)
  - Variable interpolation via render()
  - PromptNotFoundError for missing templates
  - Missing variable raises KeyError
  - Cache can be cleared
  - All four production templates load without error
  - The system_prompt template contains expected placeholder markers
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.core.exceptions import PromptNotFoundError
from app.prompts.prompt_loader import PromptLoader, _cache


@pytest.fixture(autouse=True)
def clear_prompt_cache():
    """Clear the prompt cache before and after each test."""
    PromptLoader.clear_cache()
    yield
    PromptLoader.clear_cache()


# ── Helpers ───────────────────────────────────────────────────────────────────


def patch_prompts_dir(tmp_path: Path):
    """Context manager that points PromptLoader to a temp directory."""
    return patch(
        "app.prompts.prompt_loader.get_settings",
        return_value=MagicMock(prompts_dir=str(tmp_path)),
    )


# ── Loading ───────────────────────────────────────────────────────────────────


class TestPromptLoaderLoad:
    def test_load_returns_file_content(self, tmp_path: Path) -> None:
        (tmp_path / "test_prompt.md").write_text("Hello from template", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            content = PromptLoader.load("test_prompt")

        assert content == "Hello from template"

    def test_load_missing_template_raises_prompt_not_found_error(self, tmp_path: Path) -> None:
        with patch_prompts_dir(tmp_path):
            with pytest.raises(PromptNotFoundError, match="missing_template"):
                PromptLoader.load("missing_template")

    def test_load_error_message_includes_expected_path(self, tmp_path: Path) -> None:
        with patch_prompts_dir(tmp_path):
            with pytest.raises(PromptNotFoundError) as exc_info:
                PromptLoader.load("no_such_file")
        assert "no_such_file" in str(exc_info.value)


# ── Caching ───────────────────────────────────────────────────────────────────


class TestPromptLoaderCache:
    def test_second_load_returns_cached_content(self, tmp_path: Path) -> None:
        template_file = tmp_path / "cached.md"
        template_file.write_text("original content", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            first = PromptLoader.load("cached")
            # Now mutate the file — second call should still return original
            template_file.write_text("changed content", encoding="utf-8")
            second = PromptLoader.load("cached")

        assert first == "original content"
        assert second == "original content"  # cached, not re-read

    def test_clear_cache_forces_re_read(self, tmp_path: Path) -> None:
        template_file = tmp_path / "refreshed.md"
        template_file.write_text("version 1", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            PromptLoader.load("refreshed")
            PromptLoader.clear_cache()
            template_file.write_text("version 2", encoding="utf-8")
            result = PromptLoader.load("refreshed")

        assert result == "version 2"

    def test_cache_is_populated_after_load(self, tmp_path: Path) -> None:
        (tmp_path / "populate.md").write_text("populate me", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            PromptLoader.load("populate")

        assert "populate" in _cache

    def test_clear_cache_empties_cache(self, tmp_path: Path) -> None:
        (tmp_path / "will_clear.md").write_text("data", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            PromptLoader.load("will_clear")

        PromptLoader.clear_cache()
        assert "will_clear" not in _cache


# ── Rendering ─────────────────────────────────────────────────────────────────


class TestPromptLoaderRender:
    def test_render_interpolates_variables(self, tmp_path: Path) -> None:
        (tmp_path / "greet.md").write_text("Hello, {name}! You are {age}.", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            result = PromptLoader.render("greet", {"name": "Sanju", "age": "25"})

        assert result == "Hello, Sanju! You are 25."

    def test_render_missing_variable_raises_key_error(self, tmp_path: Path) -> None:
        (tmp_path / "needs_var.md").write_text("Hello {name}, how is {mood}?", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            with pytest.raises(KeyError):
                PromptLoader.render("needs_var", {"name": "Sanju"})

    def test_render_with_empty_variables(self, tmp_path: Path) -> None:
        (tmp_path / "no_vars.md").write_text("No placeholders here.", encoding="utf-8")

        with patch_prompts_dir(tmp_path):
            result = PromptLoader.render("no_vars", {})

        assert result == "No placeholders here."

    def test_render_raises_prompt_not_found_for_missing_file(self, tmp_path: Path) -> None:
        with patch_prompts_dir(tmp_path):
            with pytest.raises(PromptNotFoundError):
                PromptLoader.render("nonexistent", {})


# ── Conversation prompt variables ─────────────────────────────────────────────


class TestConversationPromptVariables:
    """
    Verify that the real conversation_prompt.md template accepts
    exactly the expected set of variables.
    """

    REQUIRED_VARS = {
        "character_profile": "Papa is a warm, caring father.",
        "retrieved_memories": "Sanju loves cricket.",
        "reflection_summary": "Sanju has been doing well.",
        "conversation_history": "Sanju: Hello.\nPapa: Hello beta.",
        "user_message": "How are you Papa?",
    }

    def test_conversation_prompt_renders_with_all_variables(self) -> None:
        """Should render without error when all variables are provided."""
        result = PromptLoader.render("conversation_prompt", self.REQUIRED_VARS)
        assert "Papa is a warm" in result
        assert "Sanju loves cricket" in result
        assert "How are you Papa?" in result

    def test_conversation_prompt_missing_variable_raises(self) -> None:
        incomplete = {k: v for k, v in self.REQUIRED_VARS.items() if k != "user_message"}
        with pytest.raises(KeyError):
            PromptLoader.render("conversation_prompt", incomplete)


# ── Production templates ──────────────────────────────────────────────────────


class TestProductionTemplates:
    """Verify all four production prompt files load correctly."""

    def test_system_prompt_loads(self) -> None:
        content = PromptLoader.load("system_prompt")
        assert len(content) > 100

    def test_conversation_prompt_loads(self) -> None:
        content = PromptLoader.load("conversation_prompt")
        assert "{character_profile}" in content
        assert "{retrieved_memories}" in content
        assert "{reflection_summary}" in content
        assert "{conversation_history}" in content
        assert "{user_message}" in content

    def test_memory_extraction_prompt_loads(self) -> None:
        content = PromptLoader.load("memory_extraction_prompt")
        assert "{conversation_text}" in content

    def test_reflection_prompt_loads(self) -> None:
        content = PromptLoader.load("reflection_prompt")
        assert "{memories_text}" in content

    def test_system_prompt_contains_fill_in_markers(self) -> None:
        """
        The system prompt should contain [FILL IN] markers until
        the user completes it. This test confirms the template
        structure is in place.
        """
        content = PromptLoader.load("system_prompt")
        assert "[FILL IN" in content or "[PAPA'S NAME]" in content
