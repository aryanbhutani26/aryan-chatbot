import uuid
from typing import TypedDict, Any
from app.database.models import Memory

class ConversationState(TypedDict):
    """
    The state shared across all nodes in the LangGraph workflow.
    """
    conversation_id: uuid.UUID
    user_message: str
    
    # Populated by load_conversation
    conversation_history: list[dict[str, Any]]
    
    # Populated by retrieve_memories
    retrieved_memories: list[Memory]
    
    # Populated by reflection fetching (optional/part of load)
    reflection_summary: str | None
    
    # Populated by build_prompt
    system_prompt: str
    final_prompt: str
    
    # Populated by generate_response
    assistant_response: str
    
    # Populated by extract_memories
    new_memories: list[dict[str, Any]]
    
    # Extensible metadata (e.g., timings, tokens, etc.)
    metadata: dict[str, Any]
