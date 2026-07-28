import logging
from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader

logger = logging.getLogger(__name__)


class EmotionDetector:
    """Uses an LLM to detect the user's emotional state from conversation."""

    VALID_EMOTIONS = {
        "sad", "anxious", "stressed", "happy", "excited", "confused",
        "lonely", "angry", "neutral", "grateful", "overwhelmed",
        "proud", "disappointed", "nostalgic",
    }

    def __init__(self, llm: BaseLLM):
        self._llm = llm

    async def detect(
        self,
        user_message: str,
        conversation_history: list[dict] | None = None,
        previous_emotion: str | None = None,
    ) -> str:
        """
        Detect the emotional state from a user message.

        Returns a single emotion label string.
        Falls back to 'neutral' on any error.
        """
        system_prompt = PromptLoader.load("emotion_detection_prompt")

        history_text = "No previous conversation."
        if conversation_history:
            history_text = "\n".join(
                f"{msg['role'].capitalize()}: {msg['content']}"
                for msg in conversation_history[-10:]
            )

        prev_emotion_text = previous_emotion or "unknown"

        human_content = (
            f"Conversation History:\n{history_text}\n\n"
            f"Current Message:\n{user_message}\n\n"
            f"Previous Emotional State:\n{prev_emotion_text}"
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_content),
        ]

        try:
            response = await self._llm.generate(messages)
            emotion = response.strip().lower().strip('"').strip("'").strip(".")

            if emotion in self.VALID_EMOTIONS:
                logger.debug(f"Detected emotion: {emotion}")
                return emotion

            logger.warning(f"LLM returned unrecognized emotion: {emotion}, defaulting to neutral")
            return "neutral"

        except Exception as exc:
            logger.error(f"Emotion detection failed: {exc}")
            return "neutral"
