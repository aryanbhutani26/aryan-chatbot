# Phase 3: Advanced Intelligence

## Goal
Add temporal context (timeline events) and emotional arc awareness so Papa understands how Sanju's feelings evolve within a conversation.

---

## Features Implemented

### 1. Timeline Context Loading
**Node:** `load_conversation` → `app/graph/nodes/load_conversation.py`
**Repository:** `TimelineRepository` → `app/repositories/timeline_repository.py`

When loading conversation context, the node now also fetches recent timeline events and formats them as a readable context string.

**How it works:**
1. Fetches the 10 most recent `TimelineEvent` records
2. Formats each event into a readable line:
   ```
   - [milestone] Got promoted at work (January 2026) with Mom: Sanju received a promotion at her company.
   - [decision] Decided to learn painting (last month): Sanju signed up for weekend art classes.
   ```
3. Stored in `state.timeline_context`

**Injected into prompt as:**
```
## Timeline of Significant Events

- [milestone] Got promoted at work (January 2026): Sanju received a promotion.
- [decision] Decided to learn painting: Sanju signed up for weekend art classes.
```

---

### 2. Emotion Arc Tracking
**Node:** `detect_emotion` → `app/graph/nodes/detect_emotion.py`
**Node:** `load_conversation` → `app/graph/nodes/load_conversation.py`

The system now tracks Sanju's emotional trajectory across the entire conversation.

**How it works:**
1. `load_conversation` initializes `emotion_history` from the DB (previous emotion)
2. `detect_emotion` appends the newly detected emotion to the list
3. Result: `["happy", "neutral", "neutral", "sad"]` — shows Sanju's mood declining

**State field:** `emotion_history: list[str]`

---

### 3. Emotion Arc Injection into Prompt
**Node:** `build_prompt` → `app/graph/nodes/build_prompt.py`
**Prompt:** `app/prompts/conversation_prompt.md`

When the emotion history has more than 1 entry, it's injected into the prompt:

```
Emotional arc this conversation: happy → neutral → neutral → sad
Note how her emotional state has evolved and respond accordingly.
```

**In the conversation prompt template:**
```markdown
## Emotional Context

Sanju's current emotional state: sad (was happy earlier)

Emotional arc this conversation: happy → neutral → neutral → sad
Note how her emotional state has evolved and respond accordingly.
```

This helps Papa:
- Notice if Sanju's mood has been declining
- Avoid being overly cheerful if she's been getting progressively sadder
- Recognize emotional triggers in the conversation

---

### 4. Conversation Goal Re-evaluation on Emotion Shifts
**Node:** `determine_conversation_goal` → `app/graph/nodes/determine_conversation_goal.py`

The conversation goal is now re-evaluated when Sanju's emotion shifts significantly mid-conversation.

**Significant shift triggers:**
```python
SIGNIFICANT_SHIFT = {
    frozenset({"happy", "excited"}): {"sad", "grief", "anger", "anxiety", "fear"},
    frozenset({"neutral", "calm"}): {"sad", "grief", "anger", "anxiety", "fear"},
    frozenset({"sad", "grief"}): {"happy", "excited"},
}
```

**Logic:**
- First message → always detect goal
- No goal set yet → always detect
- Emotion shifted significantly → re-detect goal
- Otherwise → keep existing goal

**Example:**
1. Sanju starts happy → goal = `celebrate`
2. She reveals bad news → emotion shifts to `sad`
3. Goal re-evaluated → changes to `comfort`

---

### 5. Enriched load_conversation Node
**File:** `app/graph/nodes/load_conversation.py`

The node now returns 6 fields instead of 2:

| Field | Source | Description |
|---|---|---|
| `conversation_history` | messages table | Recent messages |
| `previous_emotion` | conversations.current_emotion | Last detected emotion |
| `conversation_goal` | conversations.conversation_goal | Current goal |
| `message_count` | conversations.message_count | Total messages |
| `timeline_context` | timeline_events table | Formatted life events |
| `emotion_history` | derived from DB + conversation | Emotion arc |

---

### 6. Updated Conversation Prompt
**File:** `app/prompts/conversation_prompt.md`

New sections in the prompt template:
- `{emotion_arc_section}` — the emotion arc string
- `{timeline_context}` — formatted timeline events

The prompt now has this structure:
```markdown
## Character Profile
{character_profile}

## Long-term Memories
{retrieved_memories}

## Recent Reflection
{reflection_summary}

## Recent Conversation
{conversation_history}

## Emotional Context
{emotion_context}
**Conversation goal:** {conversation_goal}
{emotion_arc_section}

## Timeline of Significant Events
{timeline_context}

## Current Message
Sanju says: {user_message}
{critique_section}
{clarification_section}
{identity_section}
{caring_section}
```

---

## Files Created/Modified

### Modified Files
| File | Changes |
|---|---|
| `app/graph/nodes/load_conversation.py` | Added timeline loading, emotion history building, returns 6 fields |
| `app/graph/nodes/detect_emotion.py` | Appends to emotion_history arc |
| `app/graph/nodes/determine_conversation_goal.py` | Added significant shift detection and re-evaluation |
| `app/graph/nodes/build_prompt.py` | Injects emotion arc, timeline context, identity hints, caring message |
| `app/prompts/conversation_prompt.md` | Added emotion_arc_section, timeline_context sections |
| `app/graph/state.py` | Added `emotion_history: list[str]` field |
