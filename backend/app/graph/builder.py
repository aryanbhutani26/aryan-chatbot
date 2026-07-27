from langgraph.graph import StateGraph, START

from app.graph.state import ConversationState
from app.graph.nodes.load_conversation import load_conversation
from app.graph.nodes.retrieve_memories import retrieve_memories
from app.graph.nodes.build_prompt import build_prompt
from app.graph.nodes.generate_response import generate_response
from app.graph.nodes.extract_memories import extract_memories
from app.graph.nodes.persist_memories import persist_memories
from app.graph.nodes.generate_reflection import generate_reflection
from app.graph.edges import setup_edges

_compiled_graph = None

import structlog

def wrap_node(node_name: str, node_func):
    async def wrapped(state: ConversationState) -> dict:
        structlog.contextvars.bind_contextvars(
            node_name=node_name,
            conversation_id=str(state.get("conversation_id", ""))
        )
        try:
            return await node_func(state)
        finally:
            structlog.contextvars.unbind_contextvars("node_name")
    return wrapped

def build_graph():
    """
    Assembles, wires, and compiles the StateGraph.
    Returns the singleton compiled instance.
    """
    global _compiled_graph
    if _compiled_graph is not None:
        return _compiled_graph

    builder = StateGraph(ConversationState)

    # Add nodes
    builder.add_node("load_conversation", wrap_node("load_conversation", load_conversation))
    builder.add_node("retrieve_memories", wrap_node("retrieve_memories", retrieve_memories))
    builder.add_node("build_prompt", wrap_node("build_prompt", build_prompt))
    builder.add_node("generate_response", wrap_node("generate_response", generate_response))
    builder.add_node("extract_memories", wrap_node("extract_memories", extract_memories))
    builder.add_node("persist_memories", wrap_node("persist_memories", persist_memories))
    builder.add_node("generate_reflection", wrap_node("generate_reflection", generate_reflection))

    # Set entry point
    builder.add_edge(START, "load_conversation")

    # Wire edges
    setup_edges(builder)

    _compiled_graph = builder.compile()
    return _compiled_graph
