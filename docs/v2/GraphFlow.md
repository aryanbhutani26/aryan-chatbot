# Graph Flow - Complete Wiring

## Overview

The LangGraph workflow has 17 nodes in a linear chain with one conditional branch at the end. Every node is wrapped with `wrap_node()` for timing and structured logging.

## Linear Chain

```
START
  -> sanitize_input
  -> load_conversation
  -> detect_emotion
  -> determine_conversation_goal
  -> retrieve_memories
  -> caring_message
  -> identity_reinforcement
  -> build_prompt
  -> generate_response
  -> validate_response
  -> self_critique
  -> check_emotional_consistency
  -> extract_memories
  -> extract_timeline_events
  -> persist_memories
  -> check_low_confidence_memories
  -> check_reflection (conditional)
      -> generate_reflection -> END
      -> END
```

## Node Details

### 1. sanitize_input (Phase 4)
- **File:** `app/graph/nodes/sanitize_input.py`
- **Service:** `InputSanitizer.sanitize()`
- **Input:** `user_message`
- **Output:** `user_message` (cleaned), `metadata.input_warnings`
- **Behavior:** Masks PII (phone, email, Aadhaar), detects injection attempts, truncates at 2000 chars

### 2. load_conversation (Phase 3)
- **File:** `app/graph/nodes/load_conversation.py`
- **Repos:** `MessageRepository`, `ConversationRepository`, `TimelineRepository`
- **Input:** `conversation_id`
- **Output:** `conversation_history`, `previous_emotion`, `conversation_goal`, `message_count`, `timeline_context`, `emotion_history`
- **Behavior:** Fetches last 20 messages, conversation metadata, 10 recent timeline events, builds emotion arc from DB

### 3. detect_emotion (Phase 1)
- **File:** `app/graph/nodes/detect_emotion.py`
- **Service:** `EmotionDetector.detect()`
- **Prompt:** `emotion_detection_prompt.md`
- **Input:** `user_message`, `conversation_history`, `previous_emotion`
- **Output:** `detected_emotion`, `emotion_history` (appended)
- **Behavior:** LLM-based 14-emotion detection; appends to emotion arc

### 4. determine_conversation_goal (Phase 1/3)
- **File:** `app/graph/nodes/determine_conversation_goal.py`
- **Service:** `ConversationGoalDetector.detect()`
- **Prompt:** `conversation_goal_detection_prompt.md`
- **Input:** `user_message`, `conversation_history`, `detected_emotion`, `previous_emotion`, `conversation_goal`, `message_count`
- **Output:** `conversation_goal`
- **Behavior:** Detects one of 7 goals. Re-evaluates on significant emotion shifts (happy->sad, neutral->anger, sad->happy). First message always triggers detection.

### 5. retrieve_memories (Phase 1 modified)
- **File:** `app/graph/nodes/retrieve_memories.py`
- **Services:** `MemoryRetriever.retrieve()`, `ReflectionService`
- **Input:** `user_message`, `conversation_id`
- **Output:** `retrieved_memories`, `reflection_summary`
- **Behavior:** Semantic search via Qdrant, filters to active-only, filters expired, touches last_referenced_at

### 6. caring_message (Phase 2)
- **File:** `app/graph/nodes/caring_message.py`
- **Prompt:** `caring_message_prompt.md`
- **Input:** `message_count`, `detected_emotion`, `conversation_goal`, `retrieved_memories`
- **Output:** `metadata.proactive_caring_message`
- **Behavior:** Fires every 10 messages (configurable). Skips during distress emotions. Generates 1-2 sentence Hinglish message.

### 7. identity_reinforcement (Phase 2)
- **File:** `app/graph/nodes/identity_reinforcement.py`
- **Service:** `IdentityReinforcer.get_reinforcement_hints()`
- **Prompt:** `identity_reinforcement_prompt.md`
- **Input:** `user_message`, `detected_emotion`, `retrieved_memories`
- **Output:** `identity_reinforcement_hints`
- **Behavior:** Filters to Identity memories, asks LLM to pick 1-2 most relevant for gentle reinforcement

### 8. build_prompt (Phase 1/2/3)
- **File:** `app/graph/nodes/build_prompt.py`
- **Prompt:** `conversation_prompt.md`
- **Input:** All state fields
- **Output:** `system_prompt`, `final_prompt`
- **Behavior:** Assembles full prompt with: character profile, memories (with emotion tags), reflection, conversation history, emotion context + arc, timeline events, goal instruction, self-critique feedback, clarification hints, identity reinforcement hints, caring message

### 9. generate_response (Core)
- **File:** `app/graph/nodes/generate_response.py`
- **Input:** `final_prompt`
- **Output:** `assistant_response`
- **Behavior:** LLM generates Papa's response

### 10. validate_response (Phase 4)
- **File:** `app/graph/nodes/validate_response.py`
- **Service:** `ResponseValidator.validate()`
- **Input:** `assistant_response`, `detected_emotion`
- **Output:** `metadata.response_validation_issues`
- **Behavior:** Soft validation. Checks for robotic language, formal tone, short responses, excessive emoji. Logs issues but does not block.

### 11. self_critique (Phase 1)
- **File:** `app/graph/nodes/self_critique.py`
- **Prompt:** `self_critique_prompt.md`
- **Input:** `conversation_history`, `reflection_summary`, `message_count`
- **Output:** `metadata.behavioral_adjustment`
- **Behavior:** Fires every 15 messages. Reviews last 8 messages. Produces single-sentence behavioral adjustment.

### 12. check_emotional_consistency (Phase 1)
- **File:** `app/graph/nodes/check_emotional_consistency.py`
- **Service:** `EmotionalConsistencyChecker.check()`
- **Prompt:** `emotional_consistency_check_prompt.md`
- **Input:** `assistant_response`, `detected_emotion`, `user_message`
- **Output:** `assistant_response` (possibly regenerated), `metadata.emotion_regen_count`
- **Behavior:** Returns CONSISTENT or INCONSISTENT. If inconsistent, re-generates with explicit emotion guidance. Max 2 regeneration attempts.

### 13. extract_memories (Phase 1 modified)
- **File:** `app/graph/nodes/extract_memories.py`
- **Service:** `MemoryExtractor.extract()`
- **Prompt:** `memory_extraction_prompt.md`
- **Input:** `user_message`, `assistant_response`, `conversation_id`, `detected_emotion`
- **Output:** `new_memories`
- **Behavior:** LLM extraction. Each memory has category, content, importance (1-10), emotion, confidence (0.0-1.0)

### 14. extract_timeline_events (Phase 1)
- **File:** `app/graph/nodes/extract_timeline_events.py`
- **Service:** `TimelineEventExtractor.extract()`
- **Prompt:** `timeline_extraction_prompt.md`
- **Input:** `user_message`, `assistant_response`, `detected_emotion`
- **Output:** `new_timeline_events`
- **Behavior:** Extracts significant life events (milestone, conflict, achievement, loss, decision, etc.)

### 15. persist_memories (Phase 1 modified)
- **File:** `app/graph/nodes/persist_memories.py`
- **Services:** `MemoryManager.persist_memories()`, `TimelineRepository.create()`
- **Input:** `new_memories`, `new_timeline_events`
- **Output:** (none - writes to DB)
- **Behavior:** For memories: embed, check Qdrant for duplicates (score > 0.85), supersede old if found, create new with emotion/confidence/expires_at, upsert to Qdrant. For timeline events: direct DB insert.

### 16. check_low_confidence_memories (Phase 1)
- **File:** `app/graph/nodes/check_low_confidence_memories.py`
- **Input:** `new_memories`
- **Output:** `metadata.needs_clarification`, `metadata.clarification_topics`
- **Behavior:** Flags memories with confidence < 0.5 for follow-up clarification

### 17. check_reflection (Conditional Edge)
- **File:** `app/graph/nodes/check_reflection.py`
- **Input:** state
- **Routes to:** `generate_reflection` (always - service internally checks threshold)
- **Behavior:** Conditional edge. Always routes to generate_reflection node, which internally checks if reflection_threshold (25 conversations) is met.

### 18. generate_reflection (Phase 2)
- **File:** `app/graph/nodes/generate_reflection.py`
- **Service:** `ReflectionService.maybe_generate_reflection()`
- **Prompt:** `reflection_prompt.md`
- **Input:** state
- **Output:** (writes to DB + Qdrant)
- **Behavior:** Checks if num_conversations / reflection_threshold > num_reflections. If so, fetches 100 memories, generates 3-section structured reflection, persists to PostgreSQL + Qdrant.

## Edge Wiring

Defined in `app/graph/edges.py`:

```python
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

builder.add_conditional_edges(
    "check_low_confidence_memories",
    check_reflection,
    {
        "generate_reflection": "generate_reflection",
        "END": END,
    },
)

builder.add_edge("generate_reflection", END)
```

## State Fields

Defined in `app/graph/state.py`:

| Field | Type | Set By |
|---|---|---|
| `conversation_id` | `uuid.UUID` | API endpoint |
| `user_message` | `str` | API endpoint |
| `conversation_history` | `list[dict]` | load_conversation |
| `retrieved_memories` | `list[Memory]` | retrieve_memories |
| `reflection_summary` | `str \| None` | retrieve_memories |
| `system_prompt` | `str` | build_prompt |
| `final_prompt` | `str` | build_prompt |
| `assistant_response` | `str` | generate_response |
| `new_memories` | `list[dict]` | extract_memories |
| `detected_emotion` | `str \| None` | detect_emotion |
| `previous_emotion` | `str \| None` | load_conversation |
| `conversation_goal` | `str \| None` | determine_conversation_goal |
| `timeline_context` | `str` | load_conversation |
| `new_timeline_events` | `list[dict]` | extract_timeline_events |
| `message_count` | `int` | load_conversation |
| `identity_reinforcement_hints` | `list[dict]` | identity_reinforcement |
| `emotion_history` | `list[str]` | load_conversation + detect_emotion |
| `metadata` | `dict[str, Any]` | multiple nodes (timings, warnings, etc.) |
