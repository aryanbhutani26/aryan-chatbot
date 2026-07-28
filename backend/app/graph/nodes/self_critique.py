import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.prompts.prompt_loader import PromptLoader
from app.core.config import get_settings
from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)


async def self_critique(state: ConversationState) -> dict:
    """
    Every N messages, Papa reviews his recent responses and adjusts behavior.
    Produces a brief behavioral adjustment note stored in metadata.
    """
    settings = get_settings()

    if not settings.enable_self_critique:
        return {}

    message_count = state.get("message_count", 0)
    if message_count == 0 or message_count % settings.self_critique_interval != 0:
        return {}

    conversation_history = state.get("conversation_history", [])
    if len(conversation_history) < 4:
        return {}

    reflection_summary = state.get("reflection_summary", "")
    recent = conversation_history[-8:]

    history_text = "\n".join(
        f"{msg['role'].capitalize()}: {msg['content']}"
        for msg in recent
    )

    system_prompt = PromptLoader.load("self_critique_prompt")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=(
                f"Recent exchanges:\n{history_text}\n\n"
                f"Reflection:\n{reflection_summary or 'No reflection available.'}"
            )
        ),
    ]

    try:
        llm = LLMFactory.create()
        critique = await llm.generate(messages)
        critique = critique.strip()

        if critique:
            metadata = dict(state.get("metadata", {}))
            metadata["behavioral_adjustment"] = critique
            logger.debug(f"Self-critique generated: {critique[:100]}")
            return {"metadata": metadata}

    except Exception as exc:
        logger.error(f"Self-critique failed: {exc}")

    return {}
