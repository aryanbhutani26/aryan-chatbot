# Phase 1: Emotional Foundation

## Goal
Give Papa the ability to understand, track, and respond to Sanju's emotional state across conversations. Establish a memory lifecycle with decay, conflict resolution, and confidence scoring.

---

## Features Implemented

### 1. Emotion Detection (14 emotions)
**Node:** `detect_emotion` → `app/graph/nodes/detect_emotion.py`
**Service:** `EmotionDetector` → `app/memory/emotion_detector.py`
**Prompt:** `app/prompts/emotion_detection_prompt.md`

Detects Sanju's emotional state from her message using LLM analysis. Supports 14 emotions:
`sad, anxious, stressed, happy, excited, confused, lonely, angry, neutral, grateful, overwhelmed, proud, disappointed, nostalgic`

**How it works:**
1. Receives `user_message`, `conversation_history`, `previous_emotion`
2. Sends to LLM with the emotion detection prompt
3. LLM returns a single lowercase emotion label
4. Appends detected emotion to `emotion_history` arc

**State fields populated:**
- `detected_emotion: str | None`
- `emotion_history: list[str]` (appended each turn)

---

### 2. Conversation Goal Detection (7 goals)
**Node:** `determine_conversation_goal` → `app/graph/nodes/determine_conversation_goal.py`
**Service:** `ConversationGoalDetector` → `app/memory/conversation_goal_detector.py`
**Prompt:** `app/prompts/conversation_goal_detection_prompt.md`

Determines what Papa should prioritize in his response.

**Goals:**
| Goal | When |
|---|---|
| `comfort` | Sanju is hurting, needs emotional support |
| `celebrate` | Sanju has good news, wants to share joy |
| `advise` | Sanju needs practical guidance |
| `listen` | Sanju wants to vent without solutions |
| `understand` | Sanju is expressing something complex |
| `encourage` | Sanju is doubting herself |
| `distract` | Sanju needs a break from heavy topics |

**Logic:**
- First message or no goal yet → always detect
- Subsequent messages → re-detect only if emotion shifted significantly (e.g., `happy → sad`, `neutral → anger`)
- Shift detection via `SIGNIFICANT_SHIFT` frozenset mapping

**State fields populated:**
- `conversation_goal: str | None`

---

### 3. Memory Emotion & Confidence Tagging
**Service:** `MemoryExtractor` → `app/memory/extractor.py`
**Prompt:** `app/prompts/memory_extraction_prompt.md` (updated)

Every extracted memory now includes:
- `emotion: str` — the emotion Sanju was feeling when the memory was formed
- `confidence: float` (0.0–1.0) — how certain the LLM is that this is a meaningful memory

**Confidence thresholds:**
- 0.8–1.0: Explicitly stated facts ("I got promoted")
- 0.5–0.8: Strongly implied information
- 0.2–0.5: Uncertain inferences

---

### 4. Memory Lifecycle & Decay
**Service:** `MemoryManager` → `app/memory/manager.py`
**Repository:** `MemoryRepository` → `app/repositories/memory_repository.py`

**Lifecycle states:**
```
active → superseded (when a duplicate is found)
active → archived (when expired)
```

**Deduplication:**
- After embedding a new memory, search Qdrant for similar existing memories (score > 0.85)
- If duplicate found: mark old memory as `superseded`, create new one

**Decay formula:**
```
expires_at = now + (importance × memory_decay_days_per_importance) days
```
Default: `importance × 30 days`. So importance=1 expires in 30 days, importance=10 in 300 days.

**Archival:**
- `archive_expired()` method scans for `ACTIVE` memories where `expires_at < now`
- Marks them as `ARCHIVED`

**Repository methods:**
- `create(category, content, importance, emotion, confidence, status, expires_at)`
- `update_status(memory_id, status, superseded_by)`
- `update_last_referenced(memory_ids)` — touched on every retrieval
- `get_active_count()`, `get_total_count()`

---

### 5. Memory Retrieval Filtering
**Service:** `MemoryRetriever` → `app/memory/retriever.py`

Updated retrieval pipeline:
1. Embed query → search Qdrant
2. Fetch full records from PostgreSQL
3. **Filter to `ACTIVE` memories only** (excludes superseded/archived)
4. **Filter out expired memories** (`expires_at > now`)
5. Sort by Qdrant score (descending)
6. Touch `last_referenced_at` for all returned memories

---

### 6. Memory Scoring Enhancement
**Service:** `MemoryScorer` → `app/memory/scorer.py`

Scoring now factors in:
- Qdrant semantic similarity score
- Memory importance (1–10)
- **Recency** (via `last_referenced_at`)
- **Confidence** score (0.0–1.0)

---

### 7. Timeline Event Extraction
**Node:** `extract_timeline_events` → `app/graph/nodes/extract_timeline_events.py`
**Service:** `TimelineEventExtractor` → `app/memory/timeline_extractor.py`
**Repository:** `TimelineRepository` → `app/repositories/timeline_repository.py`
**Prompt:** `app/prompts/timeline_extraction_prompt.md`
**Model:** `TimelineEvent` → `app/database/models.py`

Extracts significant life events from conversations. Stored in a dedicated `timeline_events` table (not mixed with memories).

**Event types:** `milestone, conflict, achievement, loss, decision, relationship_change, goal_set, goal_achieved`

**Fields:**
- `event_type`, `title`, `description`, `person_involved`, `event_date`, `importance` (1–10), `emotion`

**Only extracts events that are:**
- Clearly stated or strongly implied
- Significant enough to remember months later
- Related to milestones, relationships, achievements, or decisions

---

### 8. Self-Critique
**Node:** `self_critique` → `app/graph/nodes/self_critique.py`
**Prompt:** `app/prompts/self_critique_prompt.md`

Every N messages (default: 15), Papa reviews his recent responses and produces a behavioral adjustment note.

**Logic:**
- Only fires when `message_count % self_critique_interval == 0`
- Requires at least 4 messages in history
- Reviews last 8 messages
- Produces a single sentence adjustment (e.g., "Papa should ask more follow-up questions before offering advice")
- Stored in `metadata.behavioral_adjustment`
- Injected into the conversation prompt as a "Behavioral adjustment note"

---

### 9. Emotional Consistency Check
**Node:** `check_emotional_consistency` → `app/graph/nodes/check_emotional_consistency.py`
**Service:** `EmotionalConsistencyChecker` → `app/memory/emotional_consistency_checker.py`
**Prompt:** `app/prompts/emotional_consistency_check_prompt.md`

After generating a response, validates that it matches Sanju's emotional state.

**Checks:**
- If Sanju is sad → does the response comfort before advising?
- If happy → does the response celebrate?
- If stressed → does the response help simplify?
- If angry → does the response validate rather than dismiss?

**Returns:** `CONSISTENT` or `INCONSISTENT`

**If inconsistent:**
- Re-generates the response with explicit emotional guidance
- Tracks `emotion_regen_count` in metadata
- Stops after `max_emotion_regen_attempts` (default: 2) to prevent infinite loops

---

### 10. Conversation Metadata Tracking
**Repository:** `ConversationRepository` → `app/repositories/conversation_repository.py`

New methods:
- `update_emotion(conversation_id, emotion)` — sets `current_emotion` + `emotion_updated_at`
- `update_goal(conversation_id, goal)` — sets `conversation_goal` + `goal_determined_at`
- `increment_message_count(conversation_id)` — increments and returns new count

---

### 11. Alembic Migration
**File:** `app/database/migrations/versions/b3c7d8e9f012_phase1_emotional_foundation.py`

Applies all schema changes in a single migration. See [DatabaseSchema.md](./DatabaseSchema.md) for full details.

---

## Files Created/Modified

### New Files
| File | Purpose |
|---|---|
| `app/graph/nodes/detect_emotion.py` | Emotion detection node |
| `app/graph/nodes/determine_conversation_goal.py` | Goal detection node |
| `app/graph/nodes/self_critique.py` | Self-critique node |
| `app/graph/nodes/check_emotional_consistency.py` | Emotional consistency node |
| `app/graph/nodes/extract_timeline_events.py` | Timeline extraction node |
| `app/graph/nodes/check_low_confidence_memories.py` | Low-confidence flagging node |
| `app/memory/emotion_detector.py` | Emotion detection service |
| `app/memory/conversation_goal_detector.py` | Goal detection service |
| `app/memory/emotional_consistency_checker.py` | Consistency checking service |
| `app/memory/timeline_extractor.py` | Timeline extraction service |
| `app/repositories/timeline_repository.py` | Timeline event data access |
| `app/prompts/emotion_detection_prompt.md` | Emotion detection prompt |
| `app/prompts/conversation_goal_detection_prompt.md` | Goal detection prompt |
| `app/prompts/self_critique_prompt.md` | Self-critique prompt |
| `app/prompts/emotional_consistency_check_prompt.md` | Consistency check prompt |
| `app/prompts/timeline_extraction_prompt.md` | Timeline extraction prompt |
| `app/database/migrations/versions/b3c7d8e9f012_phase1_emotional_foundation.py` | DB migration |

### Modified Files
| File | Changes |
|---|---|
| `app/database/models.py` | Added fields to Conversation, Memory, Reflection; new TimelineEvent model |
| `app/graph/state.py` | Added `detected_emotion`, `previous_emotion`, `conversation_goal`, `timeline_context`, `new_timeline_events`, `emotion_history` |
| `app/graph/builder.py` | Registered 6 new nodes |
| `app/graph/edges.py` | Wired new nodes into graph flow |
| `app/memory/extractor.py` | Added `emotion` and `confidence` to extracted memories |
| `app/memory/scorer.py` | Added confidence factor to scoring |
| `app/memory/manager.py` | Added deduplication, emotion/confidence, expiry, archive_expired |
| `app/memory/retriever.py` | Added active-only filtering, expiry filtering |
| `app/memory/reflection.py` | Added emotion in memories text, reflection_type |
| `app/repositories/memory_repository.py` | Added emotion, confidence, status, expires_at, superseded_by fields |
| `app/repositories/conversation_repository.py` | Added update_emotion, update_goal, increment_message_count |
| `app/repositories/reflection_repository.py` | Added reflection_type parameter |
| `app/prompts/memory_extraction_prompt.md` | Added emotion and confidence fields |
| `app/prompts/conversation_prompt.md` | Added emotion context and goal sections |
| `app/core/config.py` | Added memory_decay_days_per_importance, caring/self_critique intervals |
| `app/database/migrations/env.py` | Added TimelineEvent import |
