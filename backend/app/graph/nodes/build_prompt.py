import logging
import json
from app.graph.state import ConversationState
from app.prompts.prompt_loader import PromptLoader

logger = logging.getLogger(__name__)

async def build_prompt(state: ConversationState) -> dict:
    """
    Assembles the final prompt by reading the system_prompt and rendering the conversation_prompt.
    """
    # 1. Prepare system_prompt
    # The system prompt should already be well-formed Markdown, we just read it.
    system_prompt = PromptLoader.load("system_prompt")
    
    # 2. Render conversation_prompt
    # We need to construct variables: {character_profile}, {retrieved_memories}, 
    # {reflection_summary}, {conversation_history}, {user_message}
    
    retrieved_memories = state.get("retrieved_memories", [])
    if retrieved_memories:
        memories_text = "\n".join(f"- [{m.category.value}] {m.content}" for m in retrieved_memories)
    else:
        memories_text = "No relevant past memories found."
        
    reflection_summary = state.get("reflection_summary", "")
    if not reflection_summary:
        reflection_summary = "No reflection summary available."
        
    conversation_history = state.get("conversation_history", [])
    if conversation_history:
        history_text = "\n".join(f"{msg['role'].capitalize()}: {msg['content']}" for msg in conversation_history)
    else:
        history_text = "No previous history."
        
    user_message = state.get("user_message", "")
    
    variables = {
        "character_profile": system_prompt, # system_prompt is the character profile
        "retrieved_memories": memories_text,
        "reflection_summary": reflection_summary,
        "conversation_history": history_text,
        "user_message": user_message
    }
    
    final_prompt = PromptLoader.render("conversation_prompt", variables)
    
    logger.debug("Built final prompt.")
    
    return {
        "system_prompt": system_prompt,
        "final_prompt": final_prompt
    }
