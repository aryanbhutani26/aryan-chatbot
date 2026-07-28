from langgraph.graph import StateGraph, START
import time

from app.graph.state import ConversationState
from app.graph.nodes.sanitize_input import sanitize_input
from app.graph.nodes.load_conversation import load_conversation
from app.graph.nodes.detect_emotion import detect_emotion
from app.graph.nodes.determine_conversation_goal import determine_conversation_goal
from app.graph.nodes.retrieve_memories import retrieve_memories
from app.graph.nodes.caring_message import caring_message
from app.graph.nodes.identity_reinforcement import identity_reinforcement
from app.graph.nodes.build_prompt import build_prompt
from app.graph.nodes.generate_response import generate_response
from app.graph.nodes.validate_response import validate_response
from app.graph.nodes.self_critique import self_critique
from app.graph.nodes.check_emotional_consistency import check_emotional_consistency
from app.graph.nodes.extract_memories import extract_memories
from app.graph.nodes.extract_timeline_events import extract_timeline_events
from app.graph.nodes.persist_memories import persist_memories
from app.graph.nodes.check_low_confidence_memories import check_low_confidence_memories
from app.graph.nodes.generate_reflection import generate_reflection
from app.graph.edges import setup_edges

_compiled_graph = None

import structlog


def wrap_node(node_name: str, node_func):
    """
    Wraps a graph node with structlog context binding and execution timing.
    Timings are stored in state['metadata']['node_timings'] for the dev dashboard.
    """
    async def wrapped(state: ConversationState) -> dict:
        structlog.contextvars.bind_contextvars(
            node_name=node_name,
            conversation_id=str(state.get("conversation_id", "")),
        )
        start = time.perf_counter()
        try:
            result = await node_func(state)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 1)

            # Store timing in metadata (merge with existing result)
            metadata = dict(state.get("metadata", {}))
            node_timings = dict(metadata.get("node_timings", {}))
            node_timings[node_name] = elapsed_ms
            metadata["node_timings"] = node_timings

            if result is None:
                result = {}
            result["metadata"] = metadata
            return result
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 1)
            structlog.contextvars.bind_contextvars(node_error=str(exc))
            structlog.get_logger().error(
                "node_failed",
                node=node_name,
                elapsed_ms=elapsed_ms,
            )
            raise
        finally:
            structlog.contextvars.unbind_contextvars("node_name")
            structlog.contextvars.unbind_contextvars("node_error")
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

    # Add nodes (all wrapped with timing)
    builder.add_node("sanitize_input", wrap_node("sanitize_input", sanitize_input))
    builder.add_node("load_conversation", wrap_node("load_conversation", load_conversation))
    builder.add_node("detect_emotion", wrap_node("detect_emotion", detect_emotion))
    builder.add_node("determine_conversation_goal", wrap_node("determine_conversation_goal", determine_conversation_goal))
    builder.add_node("retrieve_memories", wrap_node("retrieve_memories", retrieve_memories))
    builder.add_node("caring_message", wrap_node("caring_message", caring_message))
    builder.add_node("identity_reinforcement", wrap_node("identity_reinforcement", identity_reinforcement))
    builder.add_node("build_prompt", wrap_node("build_prompt", build_prompt))
    builder.add_node("generate_response", wrap_node("generate_response", generate_response))
    builder.add_node("validate_response", wrap_node("validate_response", validate_response))
    builder.add_node("self_critique", wrap_node("self_critique", self_critique))
    builder.add_node("check_emotional_consistency", wrap_node("check_emotional_consistency", check_emotional_consistency))
    builder.add_node("extract_memories", wrap_node("extract_memories", extract_memories))
    builder.add_node("extract_timeline_events", wrap_node("extract_timeline_events", extract_timeline_events))
    builder.add_node("persist_memories", wrap_node("persist_memories", persist_memories))
    builder.add_node("check_low_confidence_memories", wrap_node("check_low_confidence_memories", check_low_confidence_memories))
    builder.add_node("generate_reflection", wrap_node("generate_reflection", generate_reflection))

    # Set entry point
    builder.add_edge(START, "sanitize_input")

    # Wire edges
    setup_edges(builder)

    _compiled_graph = builder.compile()
    return _compiled_graph
