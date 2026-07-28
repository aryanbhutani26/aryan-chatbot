"""
Application configuration.

All settings are loaded from environment variables via pydantic-settings.
No secrets or configurable values are hardcoded anywhere in the application.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for Project Sanju backend."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ────────────────────────────────────────────────────────────
    app_name: str = "Project Sanju"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"

    # ── CORS ───────────────────────────────────────────────────────────────────
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # ── Database (Supabase PostgreSQL) ─────────────────────────────────────────
    database_url: str = ""

    # ── Hugging Face ───────────────────────────────────────────────────────────
    # Accepts both HUGGINGFACE_API_KEY and the legacy HUGGINGFACEHUB_API_TOKEN
    huggingface_api_key: str = ""
    huggingfacehub_api_token: str = ""

    @property
    def hf_token(self) -> str:
        """Return whichever HF token is configured."""
        return self.huggingface_api_key or self.huggingfacehub_api_token

    # ── LLM ────────────────────────────────────────────────────────────────────
    llm_provider: str = "hunyuan"
    llm_temperature: float = 0.7
    llm_model_id: str = "tencent/Hy3"

    # ── Qdrant Cloud ───────────────────────────────────────────────────────────
    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_memories_collection: str = "memories"
    qdrant_reflections_collection: str = "reflections"

    # ── Embeddings ─────────────────────────────────────────────────────────────
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384

    # ── Prompts ────────────────────────────────────────────────────────────────
    prompts_dir: str = str(Path(__file__).parent.parent / "prompts")

    # ── Memory ─────────────────────────────────────────────────────────────────
    memory_retrieval_top_k: int = 5
    memory_retrieval_score_threshold: float = 0.6
    reflection_threshold: int = 25
    conversation_history_limit: int = 20

    # ── Memory Decay ───────────────────────────────────────────────────────────
    memory_decay_days_per_importance: int = 30

    # ── Papa's Habits ──────────────────────────────────────────────────────────
    caring_message_interval: int = 10
    self_critique_interval: int = 15
    enable_caring_messages: bool = True
    enable_self_critique: bool = True

    # ── Emotional Consistency ──────────────────────────────────────────────────
    max_emotion_regen_attempts: int = 2


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
