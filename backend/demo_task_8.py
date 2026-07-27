import asyncio
import sys
import logging
from pathlib import Path
import uuid
from typing import Any

# Setup simple console logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sys.path.append(str(Path(__file__).parent))

from app.graph.builder import build_graph
from app.graph.state import ConversationState

async def main():
    logger.info("Initializing LangGraph for Task 8 Demo...")
    
    # We will build the graph. To avoid hitting real DB/Qdrant without setup,
    # in a real demo we would want to ensure the services are up or mocked.
    # But as per instructions: Invoke the compiled graph with a real user_message
    
    graph = build_graph()
    
    conversation_id = uuid.uuid4()
    
    initial_state: ConversationState = {
        "conversation_id": conversation_id,
        "user_message": "Tell me about what Papa used to do on Sundays.",
        "conversation_history": [],
        "retrieved_memories": [],
        "reflection_summary": None,
        "system_prompt": "",
        "final_prompt": "",
        "assistant_response": "",
        "new_memories": [],
        "metadata": {}
    }
    
    logger.info(f"Invoking graph for conversation: {conversation_id}")
    
    # Run the graph
    # LangGraph 0.1 async execution
    try:
        final_state = await graph.ainvoke(initial_state)
        
        logger.info("\n=== Graph Execution Completed ===")
        logger.info(f"Assistant Response: {final_state.get('assistant_response')}")
        logger.info(f"New Memories Extracted: {final_state.get('new_memories')}")
    except Exception as exc:
        logger.error(f"Graph execution failed: {exc}")

if __name__ == "__main__":
    asyncio.run(main())
