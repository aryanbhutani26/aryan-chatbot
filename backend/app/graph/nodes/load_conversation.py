import logging
from app.graph.state import ConversationState
from app.repositories.message_repository import MessageRepository
from app.database.session import get_session_factory
from app.core.config import get_settings

logger = logging.getLogger(__name__)

async def load_conversation(state: ConversationState) -> dict:
    """
    Fetches recent messages via MessageRepository.
    Returns the updated state with conversation_history.
    """
    conversation_id = state.get("conversation_id")
    if not conversation_id:
        logger.warning("No conversation_id provided to load_conversation node.")
        return {"conversation_history": []}

    settings = get_settings()
    repo = MessageRepository()
    
    async with get_session_factory()() as session:
        messages = await repo.get_recent(
            session,
            conversation_id,
            limit=settings.conversation_history_limit
        )
        
    history = [
        {"role": msg.role.value, "content": msg.content}
        for msg in messages
    ]
    
    logger.debug(f"Loaded {len(history)} messages for conversation {conversation_id}.")
    return {"conversation_history": history}
