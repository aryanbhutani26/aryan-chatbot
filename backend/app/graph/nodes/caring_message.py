import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.prompts.prompt_loader import PromptLoader
from app.core.config import get_settings
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)


async def caring_message(state: ConversationState) -> dict:
    """
    Periodically generates a proactive caring message from Papa.
    Only fires when message_count hits a configured interval and the user
    is not in the middle of an active emotional conversation.
    """
    settings = get_settings()

    if not settings.enable_caring_messages:
        return {}

    message_count = state.get("message_count", 0)
    if message_count == 0 or message_count % settings.caring_message_interval != 0:
        return {}

    detected_emotion = state.get("detected_emotion", "neutral")
    conversation_goal = state.get("conversation_goal", "listen")
    retrieved_memories = state.get("retrieved_memories", [])
    metadata = dict(state.get("metadata", {}))

    # Don't send caring message during emotional distress — it could feel dismissive
    if detected_emotion in ("sad", "grief", "anger", "anxiety", "fear"):
        return {}

    memories_text = ""
    if retrieved_memories:
        memories_text = "\n".join(
            f"- [{m.category.value}] {m.content}"
            for m in retrieved_memories[:5]
        )

    system_prompt = PromptLoader.load("caring_message_prompt")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=(
                f"Sanju's current emotional state: {detected_emotion}\n"
                f"Conversation goal: {conversation_goal}\n\n"
                f"Recent memories:\n{memories_text or 'No memories available.'}"
            )
        ),
    ]

    try:
        llm = LLMFactory.create()
        caring_text = await llm.generate(messages)
        caring_text = caring_text.strip()

        if caring_text:
            metadata["proactive_caring_message"] = caring_text
            logger.debug(f"Proactive caring message generated: {caring_text[:80]}")
            return {"metadata": metadata}

    except Exception as exc:
        logger.error(f"Caring message generation failed: {exc}")

    return {}
