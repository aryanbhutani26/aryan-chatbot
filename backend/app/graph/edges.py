from langgraph.graph import END

from app.graph.nodes.load_conversation import load_conversation
from app.graph.nodes.retrieve_memories import retrieve_memories
from app.graph.nodes.build_prompt import build_prompt
from app.graph.nodes.generate_response import generate_response
from app.graph.nodes.extract_memories import extract_memories
from app.graph.nodes.persist_memories import persist_memories
from app.graph.nodes.check_reflection import check_reflection
from app.graph.nodes.generate_reflection import generate_reflection

def setup_edges(builder):
    """
    Wires the edges for the LangGraph workflow.
    """
    builder.add_edge("load_conversation", "retrieve_memories")
    builder.add_edge("retrieve_memories", "build_prompt")
    builder.add_edge("build_prompt", "generate_response")
    builder.add_edge("generate_response", "extract_memories")
    builder.add_edge("extract_memories", "persist_memories")
    
    # Conditional edge after persist_memories
    builder.add_conditional_edges(
        "persist_memories",
        check_reflection,
        {
            "generate_reflection": "generate_reflection",
            "END": END
        }
    )
    
    builder.add_edge("generate_reflection", END)
