from langgraph.graph import END

from app.graph.nodes.check_reflection import check_reflection


def setup_edges(builder):
    """
    Wires the edges for the LangGraph workflow.

    Flow:
    sanitize_input
      → load_conversation
      → detect_emotion
      → determine_conversation_goal
      → retrieve_memories
      → caring_message
      → identity_reinforcement
      → build_prompt
      → generate_response
      → validate_response
      → self_critique
      → check_emotional_consistency
      → extract_memories
      → extract_timeline_events
      → persist_memories
      → check_low_confidence_memories
      → check_reflection (conditional)
        → generate_reflection → END
        → END
    """
    builder.add_edge("sanitize_input", "load_conversation")
    builder.add_edge("load_conversation", "detect_emotion")
    builder.add_edge("detect_emotion", "determine_conversation_goal")
    builder.add_edge("determine_conversation_goal", "retrieve_memories")
    builder.add_edge("retrieve_memories", "caring_message")
    builder.add_edge("caring_message", "identity_reinforcement")
    builder.add_edge("identity_reinforcement", "build_prompt")
    builder.add_edge("build_prompt", "generate_response")
    builder.add_edge("generate_response", "validate_response")
    builder.add_edge("validate_response", "self_critique")
    builder.add_edge("self_critique", "check_emotional_consistency")
    builder.add_edge("check_emotional_consistency", "extract_memories")
    builder.add_edge("extract_memories", "extract_timeline_events")
    builder.add_edge("extract_timeline_events", "persist_memories")
    builder.add_edge("persist_memories", "check_low_confidence_memories")

    # Conditional edge after check_low_confidence_memories
    builder.add_conditional_edges(
        "check_low_confidence_memories",
        check_reflection,
        {
            "generate_reflection": "generate_reflection",
            "END": END,
        },
    )

    builder.add_edge("generate_reflection", END)
