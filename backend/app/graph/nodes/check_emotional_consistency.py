import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.memory.emotional_consistency_checker import EmotionalConsistencyChecker
from app.core.config import get_settings

logger = logging.getLogger(__name__)


async def check_emotional_consistency(state: ConversationState) -> dict:
    """
    Validate that the assistant response matches the user's emotional state.
    If mismatch, regenerate with emotional guidance.
    Prevents infinite loops via metadata['emotion_regen_count'].
    """
    assistant_response = state.get("assistant_response", "")
    detected_emotion = state.get("detected_emotion", "neutral")
    user_message = state.get("user_message", "")

    if not assistant_response or not user_message:
        return {}

    settings = get_settings()
    metadata = dict(state.get("metadata", {}))
    regen_count = metadata.get("emotion_regen_count", 0)

    if regen_count >= settings.max_emotion_regen_attempts:
        logger.debug(f"Max regen attempts ({regen_count}) reached, accepting response.")
        return {}

    llm = LLMFactory.create()
    checker = EmotionalConsistencyChecker(llm)

    is_consistent = await checker.check(
        user_message=user_message,
        assistant_response=assistant_response,
        detected_emotion=detected_emotion,
    )

    if not is_consistent:
        logger.info(
            f"Emotional inconsistency detected (emotion={detected_emotion}, "
            f"attempt={regen_count + 1}). Regenerating response."
        )
        # Re-invoke the LLM with the emotional context
        from langchain_core.messages import SystemMessage, HumanMessage

        system_prompt = state.get("system_prompt", "")
        final_prompt = state.get("final_prompt", "")

        emotion_guidance = (
            f"\n\nIMPORTANT: Sanju is feeling {detected_emotion}. "
            f"Your response must acknowledge and address this emotional state. "
            f"Match your tone and approach accordingly."
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=final_prompt + emotion_guidance),
        ]

        try:
            new_response = await llm.generate(messages)
            metadata["emotion_regen_count"] = regen_count + 1
            return {"assistant_response": new_response, "metadata": metadata}
        except Exception as exc:
            logger.error(f"Regeneration failed: {exc}")
            return {}

    return {}
