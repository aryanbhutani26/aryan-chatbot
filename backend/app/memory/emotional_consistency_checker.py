import logging
from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader

logger = logging.getLogger(__name__)


class EmotionalConsistencyChecker:
    """Validates that responses match the user's emotional state."""

    def __init__(self, llm: BaseLLM):
        self._llm = llm

    async def check(
        self,
        user_message: str,
        assistant_response: str,
        detected_emotion: str,
    ) -> bool:
        """
        Check if the assistant's response is emotionally consistent.

        Returns True if consistent, False if mismatch.
        """
        system_prompt = PromptLoader.load("emotional_consistency_check_prompt")

        human_content = (
            f"Daughter's Message:\n{user_message}\n\n"
            f"Detected Emotion:\n{detected_emotion}\n\n"
            f"Father's Response:\n{assistant_response}"
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_content),
        ]

        try:
            response = await self._llm.generate(messages)
            result = response.strip().upper()

            is_consistent = "CONSISTENT" in result and "INCONSISTENT" not in result
            logger.debug(f"Emotion consistency check: {'CONSISTENT' if is_consistent else 'INCONSISTENT'}")
            return is_consistent

        except Exception as exc:
            logger.error(f"Emotional consistency check failed: {exc}")
            return True  # Default to accepting the response on error
