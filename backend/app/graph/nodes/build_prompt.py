import logging
from app.graph.state import ConversationState
from app.prompts.prompt_loader import PromptLoader
from app.llm.factory import LLMFactory
from app.memory.identity_reinforcer import IdentityReinforcer

logger = logging.getLogger(__name__)


async def build_prompt(state: ConversationState) -> dict:
    """
    Assembles the final prompt with emotion, goal, timeline, self-critique,
    caring message, and identity reinforcement context.
    """
    system_prompt = PromptLoader.load("system_prompt")

    retrieved_memories = state.get("retrieved_memories", [])
    if retrieved_memories:
        memories_text = "\n".join(
            f"- [{m.category.value}] {m.content}"
            + (f" (emotion={m.emotion})" if m.emotion else "")
            for m in retrieved_memories
        )
    else:
        memories_text = "No relevant past memories found."

    reflection_summary = state.get("reflection_summary", "")
    if not reflection_summary:
        reflection_summary = "No reflection summary available."

    conversation_history = state.get("conversation_history", [])
    if conversation_history:
        history_text = "\n".join(
            f"{msg['role'].capitalize()}: {msg['content']}" for msg in conversation_history
        )
    else:
        history_text = "No previous history."

    user_message = state.get("user_message", "")

    # ── Emotional context ─────────────────────────────────────────────────────
    detected_emotion = state.get("detected_emotion", "neutral")
    previous_emotion = state.get("previous_emotion")

    emotion_context = f"Sanju's current emotional state: {detected_emotion}"
    if previous_emotion and previous_emotion != detected_emotion:
        emotion_context += f" (was {previous_emotion} earlier)"

    # ── Conversation goal ─────────────────────────────────────────────────────
    conversation_goal = state.get("conversation_goal", "listen")
    goal_instruction = _goal_to_instruction(conversation_goal)

    # ── Timeline context ──────────────────────────────────────────────────────
    timeline_context = state.get("timeline_context", "")
    if not timeline_context:
        timeline_context = "No significant life events on record."

    # ── Self-critique feedback ────────────────────────────────────────────────
    metadata = state.get("metadata", {})
    behavioral_adjustment = metadata.get("behavioral_adjustment", "")
    critique_section = ""
    if behavioral_adjustment:
        critique_section = (
            f"\n\nBehavioral adjustment note (from self-reflection):\n"
            f"{behavioral_adjustment}"
        )

    # ── Needs clarification ───────────────────────────────────────────────────
    needs_clarification = metadata.get("needs_clarification", False)
    clarification_section = ""
    if needs_clarification:
        topics = metadata.get("clarification_topics", [])
        clarification_section = (
            f"\n\nSome things Sanju said were unclear. If natural, ask a gentle "
            f"follow-up to clarify: {', '.join(topics[:3])}"
        )

    # ── Identity reinforcement ────────────────────────────────────────────────
    identity_hints = state.get("identity_reinforcement_hints", [])
    identity_section = ""
    if identity_hints:
        hints_text = "\n".join(
            f"- {h['reinforcement_hint']} (memory: {h['memory_content'][:60]})"
            for h in identity_hints
        )
        identity_section = (
            f"\n\nGently weave in these aspects of Sanju's identity if natural:\n"
            f"{hints_text}"
        )

    # ── Proactive caring message ──────────────────────────────────────────────
    caring_message = metadata.get("proactive_caring_message", "")
    caring_section = ""
    if caring_message:
        caring_section = (
            f"\n\nYou also wanted to send Sanju a quick caring message. "
            f"Include this naturally in your response, or as a separate short message:\n"
            f'"{caring_message}"'
        )

    # ── Emotional arc ─────────────────────────────────────────────────────────
    emotion_history = state.get("emotion_history", [])
    emotion_arc_section = ""
    if len(emotion_history) > 1:
        arc_str = " → ".join(emotion_history)
        emotion_arc_section = (
            f"\n\nEmotional arc this conversation: {arc_str}\n"
            f"Note how her emotional state has evolved and respond accordingly."
        )

    variables = {
        "character_profile": system_prompt,
        "retrieved_memories": memories_text,
        "reflection_summary": reflection_summary,
        "conversation_history": history_text,
        "user_message": user_message,
        "emotion_context": emotion_context,
        "conversation_goal": goal_instruction,
        "timeline_context": timeline_context,
        "critique_section": critique_section,
        "clarification_section": clarification_section,
        "identity_section": identity_section,
        "caring_section": caring_section,
        "emotion_arc_section": emotion_arc_section,
    }

    final_prompt = PromptLoader.render("conversation_prompt", variables)

    logger.debug("Built final prompt.")

    return {
        "system_prompt": system_prompt,
        "final_prompt": final_prompt,
    }


def _goal_to_instruction(goal: str) -> str:
    """Convert a conversation goal into a behavioral instruction."""
    instructions = {
        "comfort": "Sanju needs emotional comfort. Lead with empathy and validate her feelings.",
        "celebrate": "Sanju has good news to share. Match her excitement and celebrate with her.",
        "advise": "Sanju is seeking guidance. Give practical, caring advice as a father would.",
        "listen": "Sanju wants to be heard. Listen actively, acknowledge, and ask gentle questions.",
        "understand": "Sanju is working through something. Help her understand her own feelings.",
        "encourage": "Sanju needs motivation. Be encouraging and remind her of her strengths.",
        "distract": "Sanju is stressed. Lighten the mood and offer distraction.",
    }
    return instructions.get(goal, "Listen actively and respond with warmth.")
