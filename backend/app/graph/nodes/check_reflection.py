import logging
from app.graph.state import ConversationState

logger = logging.getLogger(__name__)

def check_reflection(state: ConversationState) -> str:
    """
    Conditional edge function that determines if we need to check for reflection generation.
    It routes to 'generate_reflection' unconditionally for now, and the ReflectionService 
    internally decides if a threshold is met. Or we can just route to 'generate_reflection' 
    and let the node handle the no-op, which is how ReflectionService is designed 
    with maybe_generate_reflection.
    
    Actually, to make the graph explicit, we'll route to 'generate_reflection'.
    """
    # For now, we always route to generate_reflection. The service internally
    # checks if the reflection_threshold is met via maybe_generate_reflection.
    return "generate_reflection"
