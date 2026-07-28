import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.memory.conversation_goal_detector import ConversationGoalDetector

logger = logging.getLogger(__name__)

# Emotion shifts that are significant enough to warrant goal re-evaluation
SIGNIFICANT_SHIFT = {
    frozenset({"happy", "excited"}): {"sad", "grief", "anger", "anxiety", "fear"},
    frozenset({"neutral", "calm"}): {"sad", "grief", "anger", "anxiety", "fear"},
    frozenset({"sad", "grief"}): {"happy", "excited"},
}


def _is_significant_shift(previous: str | None, current: str | None) -> bool:
    """Check if the emotion shift is significant enough to re-evaluate the goal."""
    if not previous or not current:
        return False
    if previous == current:
        return False
    for sources, targets in SIGNIFICANT_SHIFT.items():
        if previous in sources and current in targets:
            return True
    return False


async def determine_conversation_goal(state: ConversationState) -> dict:
    """
    Determine the goal of this conversation.

    - First message: always detect goal.
    - Subsequent messages: re-detect only if emotion shifted significantly
      (e.g. happy → sad), or if no goal is set yet.
    """
    conversation_goal = state.get("conversation_goal")
    previous_emotion = state.get("previous_emotion")
    detected_emotion = state.get("detected_emotion", "neutral")
    message_count = state.get("message_count", 0)

    # First message or no goal yet — always detect
    if not conversation_goal or message_count == 0:
        return await _detect_goal(state)

    # Re-evaluate if emotion shifted significantly mid-conversation
    if _is_significant_shift(previous_emotion, detected_emotion):
        logger.info(
            f"Emotion shifted {previous_emotion} → {detected_emotion}. "
            f"Re-evaluating conversation goal."
        )
        return await _detect_goal(state)

    return {}


async def _detect_goal(state: ConversationState) -> dict:
    """Run the LLM-based goal detector."""
    user_message = state.get("user_message", "")
    conversation_history = state.get("conversation_history", [])
    detected_emotion = state.get("detected_emotion", "neutral")

    if not user_message:
        return {"conversation_goal": "listen"}

    llm = LLMFactory.create()
    detector = ConversationGoalDetector(llm)

    goal = await detector.detect(
        user_message=user_message,
        conversation_history=conversation_history,
        detected_emotion=detected_emotion,
    )

    return {"conversation_goal": goal}
