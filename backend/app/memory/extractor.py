import json
import logging
from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader

logger = logging.getLogger(__name__)


class MemoryExtractor:
    """Uses an LLM to extract structured memories from a conversation turn."""

    def __init__(self, llm: BaseLLM):
        self._llm = llm

    async def extract(
        self,
        user_message: str,
        assistant_message: str | None = None,
        emotion: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Extract memories from a conversation turn.

        Args:
            user_message: The latest message from the user.
            assistant_message: The assistant's response (optional).
            emotion: The detected emotional state (optional).

        Returns:
            A list of dictionaries with keys:
            category, content, importance, emotion, confidence.
            Returns an empty list if nothing meaningful is found or parsing fails.
        """
        system_prompt = PromptLoader.load("memory_extraction_prompt")

        turn_content = f"User: {user_message}"
        if assistant_message:
            turn_content += f"\nAssistant: {assistant_message}"
        if emotion:
            turn_content += f"\n[Detected Emotion: {emotion}]"

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=turn_content),
        ]

        try:
            response = await self._llm.generate(messages)

            # The prompt instructs the LLM to output ONLY JSON array.
            # We strip out any markdown code block formatting in case it ignores instructions.
            clean_response = response.strip()
            if clean_response.startswith("```json"):
                clean_response = clean_response[7:]
            if clean_response.startswith("```"):
                clean_response = clean_response[3:]
            if clean_response.endswith("```"):
                clean_response = clean_response[:-3]

            clean_response = clean_response.strip()

            if not clean_response or clean_response == "[]":
                return []

            parsed = json.loads(clean_response)

            if not isinstance(parsed, list):
                logger.warning(f"Extracted memories is not a list: {parsed}")
                return []

            # Validate schema
            valid_memories = []
            for mem in parsed:
                if isinstance(mem, dict) and "category" in mem and "content" in mem and "importance" in mem:
                    valid_memories.append({
                        "category": str(mem["category"]),
                        "content": str(mem["content"]),
                        "importance": int(mem["importance"]),
                        "emotion": str(mem.get("emotion", emotion or "neutral")),
                        "confidence": float(mem.get("confidence", 0.8)),
                    })
                else:
                    logger.warning(f"Invalid memory schema: {mem}")

            logger.debug(f"Extracted {len(valid_memories)} valid memories from turn.")
            return valid_memories

        except json.JSONDecodeError as exc:
            logger.error(f"Failed to parse memory extraction JSON: {exc}. Response was: {response}")
            return []
        except Exception as exc:
            logger.error(f"Memory extraction failed: {exc}")
            return []
