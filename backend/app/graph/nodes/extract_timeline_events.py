import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.memory.timeline_extractor import TimelineEventExtractor

logger = logging.getLogger(__name__)


async def extract_timeline_events(state: ConversationState) -> dict:
    """
    Extract significant life events from the conversation turn.
    Timeline events are stored separately from memories.
    """
    user_message = state.get("user_message", "")
    assistant_response = state.get("assistant_response", "")
    detected_emotion = state.get("detected_emotion", "neutral")

    if not user_message:
        return {"new_timeline_events": []}

    llm = LLMFactory.create()
    extractor = TimelineEventExtractor(llm)

    events = await extractor.extract(
        user_message=user_message,
        assistant_message=assistant_response,
        emotion=detected_emotion,
    )

    return {"new_timeline_events": events}
