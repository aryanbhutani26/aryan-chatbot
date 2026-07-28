import uuid
from typing import TypedDict, Any
from app.database.models import Memory


class ConversationState(TypedDict, total=False):
    """
    The state shared across all nodes in the LangGraph workflow.

    Fields marked with (F1), (F2), etc. indicate which feature added them.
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

    # (F1) Populated by detect_emotion
    detected_emotion: str | None
    previous_emotion: str | None

    # (F4) Populated by load_conversation or determine_conversation_goal
    conversation_goal: str | None

    # (F8) Populated by load_conversation (timeline context string)
    timeline_context: str

    # (F8) Populated by extract_timeline_events
    new_timeline_events: list[dict[str, Any]]

    # (F10) Populated by load_conversation
    message_count: int

    # (F12) Populated by identity_reinforcement node
    identity_reinforcement_hints: list[dict[str, str]]

    # (F13) Populated by load_conversation and detect_emotion — emotion arc across the conversation
    emotion_history: list[str]

    # Extensible metadata (e.g., timings, tokens, stream_queue, etc.)
    metadata: dict[str, Any]
