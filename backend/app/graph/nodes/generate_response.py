import logging
import asyncio
from langchain_core.messages import SystemMessage, HumanMessage
from app.graph.state import ConversationState
from app.llm.factory import LLMFactory
from app.core.exceptions import LLMUnavailableError

logger = logging.getLogger(__name__)

async def generate_response(state: ConversationState) -> dict:
    """
    Calls the LLM to generate the final response.
    Returns a fallback message on LLMUnavailableError.
    If a stream_queue is provided in metadata, tokens will be pushed there.
    """
    system_prompt = state.get("system_prompt", "")
    final_prompt = state.get("final_prompt", "")
    
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=final_prompt)
    ]
    
    llm = LLMFactory.create()
    
    stream_queue = state.get("metadata", {}).get("stream_queue")
    
    try:
        if stream_queue:
            response_chunks = []
            async for token in llm.stream(messages):
                response_chunks.append(token)
                await stream_queue.put(token)
            
            # Put Sentinel
            await stream_queue.put(None)
            response = "".join(response_chunks)
            logger.debug("Successfully streamed response from LLM.")
        else:
            response = await llm.generate(messages)
            logger.debug("Successfully generated response from LLM.")
    except LLMUnavailableError as exc:
        logger.error(f"LLM Unavailable: {exc}")
        response = "I'm sorry, I'm having trouble thinking right now. Please try again later."
        if stream_queue:
            await stream_queue.put(response)
            await stream_queue.put(None)
    except asyncio.CancelledError:
        logger.warning("Generation cancelled by client.")
        raise
        
    return {"assistant_response": response}
