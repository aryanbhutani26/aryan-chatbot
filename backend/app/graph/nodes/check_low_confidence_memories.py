import logging
from app.graph.state import ConversationState

logger = logging.getLogger(__name__)

CLARIFICATION_THRESHOLD = 0.5


async def check_low_confidence_memories(state: ConversationState) -> dict:
    """
    Check if any newly extracted memories have low confidence.
    If so, flag them so a follow-up clarification can happen.
    """
    new_memories = state.get("new_memories", [])

    low_confidence = [
        m for m in new_memories
        if m.get("confidence", 1.0) < CLARIFICATION_THRESHOLD
    ]

    if low_confidence:
        clarification_topics = [m.get("content", "") for m in low_confidence]
        metadata = dict(state.get("metadata", {}))
        metadata["needs_clarification"] = True
        metadata["clarification_topics"] = clarification_topics
        logger.debug(f"Found {len(low_confidence)} low-confidence memories.")
        return {"metadata": metadata}

    return {}
