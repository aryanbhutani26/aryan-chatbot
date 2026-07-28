import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.memory.extractor import MemoryExtractor
from app.memory.scorer import MemoryScorer

logger = logging.getLogger(__name__)


async def extract_memories(state: ConversationState) -> dict:
    """
    Extracts and scores memories from the conversation turn using the LLM.
    Passes the detected emotion so memories are tagged with emotional context.
    """
    user_message = state.get("user_message", "")
    assistant_response = state.get("assistant_response", "")
    detected_emotion = state.get("detected_emotion", "neutral")

    if not user_message:
        return {"new_memories": []}

    llm = LLMFactory.create()
    extractor = MemoryExtractor(llm)

    extracted_memories = await extractor.extract(
        user_message=user_message,
        assistant_message=assistant_response,
        emotion=detected_emotion,
    )

    if not extracted_memories:
        logger.debug("No meaningful memories extracted from this turn.")
        return {"new_memories": []}

    # Score memories (scoring now considers confidence)
    for mem in extracted_memories:
        mem["importance"] = MemoryScorer.score(
            category=mem["category"],
            content=mem["content"],
            base_importance=mem["importance"],
            confidence=mem.get("confidence", 0.8),
        )

    logger.debug(f"Extracted and scored {len(extracted_memories)} memories.")
    return {"new_memories": extracted_memories}
