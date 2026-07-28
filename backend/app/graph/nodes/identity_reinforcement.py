import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.memory.identity_reinforcer import IdentityReinforcer
from app.repositories.memory_repository import MemoryRepository
from app.database.session import get_session_factory

logger = logging.getLogger(__name__)


async def identity_reinforcement(state: ConversationState) -> dict:
    """
    Identify identity memories that should be gently reinforced
    in Papa's response. Runs before build_prompt.
    """
    user_message = state.get("user_message", "")
    detected_emotion = state.get("detected_emotion", "neutral")
    retrieved_memories = state.get("retrieved_memories", [])

    if not user_message or not retrieved_memories:
        return {"identity_reinforcement_hints": []}

    identity_memories = IdentityReinforcer.filter_identity_memories(retrieved_memories)

    if not identity_memories:
        return {"identity_reinforcement_hints": []}

    llm = LLMFactory.create()
    reinforcer = IdentityReinforcer(llm)

    hints = await reinforcer.get_reinforcement_hints(
        identity_memories=identity_memories,
        user_message=user_message,
        detected_emotion=detected_emotion,
    )

    return {"identity_reinforcement_hints": hints}
