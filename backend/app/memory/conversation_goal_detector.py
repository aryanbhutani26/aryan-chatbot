import logging
from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader

logger = logging.getLogger(__name__)


class ConversationGoalDetector:
    """Uses an LLM to determine the primary goal of a conversation."""

    VALID_GOALS = {
        "comfort", "celebrate", "advise", "listen",
        "understand", "encourage", "distract",
    }

    def __init__(self, llm: BaseLLM):
        self._llm = llm

    async def detect(
        self,
        user_message: str,
        conversation_history: list[dict] | None = None,
        detected_emotion: str = "neutral",
    ) -> str:
        """
        Detect the conversation goal from the user's message.

        Returns a single goal label string.
        Falls back to 'listen' on any error.
        """
        system_prompt = PromptLoader.load("conversation_goal_detection_prompt")

        history_text = "No previous conversation."
        if conversation_history:
            history_text = "\n".join(
                f"{msg['role'].capitalize()}: {msg['content']}"
                for msg in conversation_history[-10:]
            )

        human_content = (
            f"Current Message:\n{user_message}\n\n"
            f"Detected Emotion:\n{detected_emotion}\n\n"
            f"Conversation History:\n{history_text}"
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_content),
        ]

        try:
            response = await self._llm.generate(messages)
            goal = response.strip().lower().strip('"').strip("'").strip(".")

            if goal in self.VALID_GOALS:
                logger.debug(f"Detected conversation goal: {goal}")
                return goal

            logger.warning(f"LLM returned unrecognized goal: {goal}, defaulting to listen")
            return "listen"

        except Exception as exc:
            logger.error(f"Conversation goal detection failed: {exc}")
            return "listen"
