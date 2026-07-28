import logging
from app.graph.state import ConversationState
from app.repositories.message_repository import MessageRepository
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.timeline_repository import TimelineRepository
from app.database.session import get_session_factory
from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Significant emotion shifts that trigger goal re-evaluation
EMOTION_SHIFT_TRIGGERS = {
    "happy": {"sad", "grief", "anger", "anxiety"},
    "neutral": {"sad", "grief", "anger", "anxiety", "fear"},
    "excited": {"sad", "grief"},
}


async def load_conversation(state: ConversationState) -> dict:
    """
    Fetches recent messages, conversation metadata, and timeline context.
    Returns conversation_history, previous_emotion, conversation_goal,
    message_count, timeline_context, and emotion_history.
    """
    conversation_id = state.get("conversation_id")
    if not conversation_id:
        logger.warning("No conversation_id provided to load_conversation node.")
        return {"conversation_history": []}

    settings = get_settings()
    msg_repo = MessageRepository()
    conv_repo = ConversationRepository()
    timeline_repo = TimelineRepository()

    async with get_session_factory()() as session:
        messages = await msg_repo.get_recent(
            session,
            conversation_id,
            limit=settings.conversation_history_limit,
        )
        conversation = await conv_repo.get_by_id(session, conversation_id)
        timeline_events = await timeline_repo.get_recent(session, limit=10)

    history = [
        {"role": msg.role.value, "content": msg.content}
        for msg in messages
    ]

    # Extract conversation metadata
    previous_emotion = conversation.current_emotion if conversation else None
    conversation_goal = conversation.conversation_goal if conversation else None
    message_count = conversation.message_count if conversation else 0

    # Build timeline context string from recent events
    timeline_context = _format_timeline(timeline_events)

    # Build emotion history from conversation messages (lightweight arc)
    emotion_history = _build_emotion_history(history, previous_emotion)

    logger.debug(f"Loaded {len(history)} messages for conversation {conversation_id}.")
    return {
        "conversation_history": history,
        "previous_emotion": previous_emotion,
        "conversation_goal": conversation_goal,
        "message_count": message_count,
        "timeline_context": timeline_context,
        "emotion_history": emotion_history,
    }


def _format_timeline(events: list) -> str:
    """Format timeline events into a readable context string."""
    if not events:
        return ""

    lines = []
    for evt in events:
        date_str = f" ({evt.event_date})" if evt.event_date else ""
        person = f" with {evt.person_involved}" if evt.person_involved else ""
        lines.append(
            f"- [{evt.event_type}] {evt.title}{date_str}{person}: "
            f"{evt.description[:120]}"
        )
    return "\n".join(lines)


def _build_emotion_history(history: list[dict], current_emotion: str | None) -> list[str]:
    """
    Build a lightweight emotion arc from the conversation history.
    Returns a list of emotion labels in chronological order.
    """
    arc = []
    if current_emotion:
        arc.append(current_emotion)
    # The actual emotion history will be enriched by detect_emotion node
    # This provides the initial state from DB
    return arc
