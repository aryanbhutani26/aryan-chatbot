import logging
import json
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader
from app.database.models import Memory, MemoryCategory

logger = logging.getLogger(__name__)


class IdentityReinforcer:
    """Identifies identity memories to gently reinforce in responses."""

    def __init__(self, llm: BaseLLM):
        self._llm = llm

    async def get_reinforcement_hints(
        self,
        identity_memories: list[Memory],
        user_message: str,
        detected_emotion: str,
    ) -> list[dict[str, str]]:
        """
        Given identity memories and the current conversation context,
        return 1-2 reinforcement hints — memories that should be
        naturally referenced in Papa's response.
        """
        if not identity_memories:
            return []

        memories_text = "\n".join(
            f"- {m.content} (importance={m.importance})"
            for m in identity_memories
        )

        system_prompt = PromptLoader.load("identity_reinforcement_prompt")

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(
                content=(
                    f"Identity Memories:\n{memories_text}\n\n"
                    f"Current context:\n"
                    f"Sanju said: {user_message}\n"
                    f"Detected emotion: {detected_emotion}"
                )
            ),
        ]

        try:
            response = await self._llm.generate(messages)

            clean = response.strip()
            if clean.startswith("```json"):
                clean = clean[7:]
            if clean.startswith("```"):
                clean = clean[3:]
            if clean.endswith("```"):
                clean = clean[:-3]
            clean = clean.strip()

            if not clean or clean == "[]":
                return []

            parsed = json.loads(clean)
            if not isinstance(parsed, list):
                return []

            valid = []
            for item in parsed:
                if isinstance(item, dict) and "memory_content" in item and "reinforcement_hint" in item:
                    valid.append({
                        "memory_content": str(item["memory_content"]),
                        "reinforcement_hint": str(item["reinforcement_hint"]),
                    })

            logger.debug(f"Identity reinforcement: {len(valid)} hints generated.")
            return valid

        except (json.JSONDecodeError, Exception) as exc:
            logger.warning(f"Identity reinforcement failed: {exc}")
            return []

    @staticmethod
    def filter_identity_memories(memories: list[Memory]) -> list[Memory]:
        """Return only memories in the Identity category, sorted by importance."""
        return sorted(
            [m for m in memories if m.category == MemoryCategory.IDENTITY],
            key=lambda m: m.importance,
            reverse=True,
        )
