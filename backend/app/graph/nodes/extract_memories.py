import logging
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.memory.extractor import MemoryExtractor
from app.memory.scorer import MemoryScorer

logger = logging.getLogger(__name__)

async def extract_memories(state: ConversationState) -> dict:
    """
    Extracts and scores memories from the conversation turn using the LLM.
    """
    user_message = state.get("user_message", "")
    assistant_response = state.get("assistant_response", "")
    
    if not user_message:
        return {"new_memories": []}
        
    llm = LLMFactory.create()
    extractor = MemoryExtractor(llm)
    
    extracted_memories = await extractor.extract(
        user_message=user_message,
        assistant_message=assistant_response
    )
    
    if not extracted_memories:
        logger.debug("No meaningful memories extracted from this turn.")
        return {"new_memories": []}
        
    # Score memories
    for mem in extracted_memories:
        mem['importance'] = MemoryScorer.score(
            category=mem['category'],
            content=mem['content'],
            base_importance=mem['importance']
        )
        
    logger.debug(f"Extracted and scored {len(extracted_memories)} memories.")
    return {"new_memories": extracted_memories}
