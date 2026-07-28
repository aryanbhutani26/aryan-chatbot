# Project Sanju v2 — Implementation Documentation

## Overview

This directory documents the four-phase upgrade of Project Sanju's AI companion system. The upgrade transforms a basic memory-augmented chatbot into an emotionally intelligent, self-correcting, safety-aware AI father figure (Papa) with long-term memory intelligence.

---

## What Changed

| Aspect | v1 (Before) | v2 (After) |
|---|---|---|
| Graph nodes | 9 | 17 |
| Emotion handling | None | 14-emotion detection, arc tracking, consistency validation |
| Memory lifecycle | Create + retrieve | Create + retrieve + supersede + archive + decay |
| Timeline events | None | Automatic extraction of life milestones |
| Reflections | Plain summary | 3-section structured (Patterns, Insights, Summary) |
| Identity memory | Passive | Active reinforcement hints injected into prompt |
| Caring messages | None | Proactive periodic check-ins |
| Self-critique | None | Periodic behavioral self-adjustment |
| Input safety | None | PII masking, injection detection, truncation |
| Response safety | None | Robotic/formal tone detection, length checks |
| Dev dashboard | None | 3 API endpoints for state, graph, memory stats |
| Node timing | None | Per-node execution timing in metadata |

---

## The Four Phases

### Phase 1: Emotional Foundation
**Goal:** Give Papa the ability to understand and track Sanju's emotions across conversations.

- 14-emotion detection via LLM
- Conversation-level emotion tracking (current_emotion, emotion_updated_at)
- Memory-level emotion tagging
- Memory confidence scoring (0.0–1.0)
- Memory lifecycle: `active → superseded → archived`
- Memory decay via `expires_at` (importance × 30 days)
- Conflict resolution: superseding duplicate memories
- Conversation goal detection (7 goals)
- Timeline event extraction (new `timeline_events` table)
- Self-critique: behavioral adjustment every N messages
- Emotional consistency check: validate response matches emotion

**Files:** 13 new/modified files, 1 Alembic migration

### Phase 2: Memory Intelligence
**Goal:** Make reflections structured and actionable, reinforce Sanju's identity, add proactive caring.

- 3-section reflection: Emotional Patterns + Actionable Insights + Summary
- InsightExtractor: parses structured reflection into sections
- Reflection type tracking (`summary` vs `insight`)
- IdentityReinforcer: selects 1–2 identity memories for gentle reinforcement
- Identity reinforcement hints injected into prompt
- Caring message generation every N messages (with emotion guard)
- Conversation prompt expanded with identity + caring sections

**Files:** 6 new/modified files, 2 new prompts

### Phase 3: Advanced Intelligence
**Goal:** Add temporal context and emotional arc awareness to Papa's responses.

- Timeline context loaded into conversation (formatted life events)
- Emotion arc tracking across conversation turns (`emotion_history: list[str]`)
- Emotion arc injected into prompt (`happy → neutral → sad`)
- Conversation goal re-evaluation on significant emotion shifts
- `load_conversation` enriched with timeline + emotion history
- `conversation_prompt.md` expanded with timeline and arc sections

**Files:** 5 modified files, 2 updated prompts

### Phase 4: Safety + Developer Dashboard
**Goal:** Add input/output safety gates and developer observability.

- `InputSanitizer`: PII masking (phone, email, Aadhaar), injection detection, truncation
- `ResponseValidator`: robotic language, formal tone, short response, excessive emoji detection
- `sanitize_input` node: first node in graph
- `validate_response` node: after generate_response
- `wrap_node()`: per-node execution timing stored in `metadata.node_timings`
- Developer Dashboard API: 3 endpoints (state, graph-info, memory-stats)
- `ChatResponse` extended with `node_timings` and `input_warnings`
- Frontend env config: `NEXT_PUBLIC_API_URL`

**Files:** 8 new/modified files, 2 new frontend config files

---

## Complete Graph Flow

```
START
  → sanitize_input          (Phase 4: PII masking, injection detection)
  → load_conversation       (Phase 3: messages, timeline, emotion history)
  → detect_emotion          (Phase 1: 14-emotion LLM detection)
  → determine_conversation_goal  (Phase 1/3: 7-goal detection, re-evaluates on shift)
  → retrieve_memories       (Phase 1: active-only, expiry filter)
  → caring_message          (Phase 2: proactive check-in every N messages)
  → identity_reinforcement  (Phase 2: 1–2 identity hints via LLM)
  → build_prompt            (Phase 1/2/3: assembles full prompt with all context)
  → generate_response       (LLM generates Papa's response)
  → validate_response       (Phase 4: tone/character validation)
  → self_critique           (Phase 1: behavioral adjustment every N messages)
  → check_emotional_consistency  (Phase 1: re-generates if emotion mismatch)
  → extract_memories        (Phase 1: LLM extraction with emotion + confidence)
  → extract_timeline_events (Phase 1: significant life event extraction)
  → persist_memories        (Phase 1: dedup, supersede, decay, archive)
  → check_low_confidence_memories  (Phase 1: flags low-confidence for clarification)
  → check_reflection        (conditional → generate_reflection or END)
    → generate_reflection   (Phase 2: structured 3-section reflection)
  → END
```

---

## Database Changes

### Migration: `b3c7d8e9f012` (Phase 1)

**conversations table:**
- `current_emotion` (VARCHAR 50, nullable)
- `emotion_updated_at` (TIMESTAMPTZ, nullable)
- `conversation_goal` (VARCHAR 50, nullable)
- `goal_determined_at` (TIMESTAMPTZ, nullable)
- `message_count` (INTEGER, default 0)

**memories table:**
- `emotion` (VARCHAR 50, nullable)
- `confidence` (FLOAT, default 0.8)
- `expires_at` (TIMESTAMPTZ, nullable)
- `status` (VARCHAR 20, default 'active') — indexed
- `superseded_by` (UUID, FK → memories.id, nullable) — indexed

**reflections table:**
- `reflection_type` (VARCHAR 20, default 'summary')

**New table: `timeline_events`**
- `id` (UUID PK)
- `conversation_id` (UUID FK → conversations.id) — indexed
- `event_type` (VARCHAR 50) — indexed
- `title` (VARCHAR 255)
- `description` (TEXT)
- `person_involved` (VARCHAR 100, nullable)
- `event_date` (VARCHAR 50, nullable)
- `importance` (INTEGER, default 5)
- `emotion` (VARCHAR 50, nullable)
- `created_at` (TIMESTAMPTZ)

---

## Configuration Settings (New)

| Setting | Default | Description |
|---|---|---|
| `memory_decay_days_per_importance` | 30 | Days per importance point for memory expiry |
| `caring_message_interval` | 10 | Send caring message every N messages |
| `self_critique_interval` | 15 | Self-critique every N messages |
| `enable_caring_messages` | True | Toggle caring messages |
| `enable_self_critique` | True | Toggle self-critique |
| `max_emotion_regen_attempts` | 2 | Max emotional consistency re-generations |

---

## API Changes

### Modified: `POST /api/v1/chat/`
**New response fields:**
- `node_timings: dict[str, float]` — per-node execution time in ms
- `input_warnings: list[str]` — PII/injection warnings

### New: `GET /api/v1/dashboard/state/{conversation_id}`
Returns conversation emotion, goal, message count, memory stats, timeline events.

### New: `GET /api/v1/dashboard/graph-info`
Returns node names, edge structure, and configuration values.

### New: `GET /api/v1/dashboard/memory-stats`
Returns active/superseded/archived counts and category breakdown.

---

## Prompts (11 total)

| Prompt | Phase | Purpose |
|---|---|---|
| `system_prompt.md` | v1 | Papa character profile |
| `conversation_prompt.md` | v1/v3 | Main conversation template (expanded) |
| `memory_extraction_prompt.md` | v1/v2 | Extract memories with emotion + confidence |
| `emotion_detection_prompt.md` | Phase 1 | 14-emotion detection |
| `conversation_goal_detection_prompt.md` | Phase 1 | 7-goal detection |
| `self_critique_prompt.md` | Phase 1 | Behavioral self-adjustment |
| `emotional_consistency_check_prompt.md` | Phase 1 | Response-emotion validation |
| `timeline_extraction_prompt.md` | Phase 1 | Life event extraction |
| `reflection_prompt.md` | Phase 2 | 3-section structured reflection |
| `caring_message_prompt.md` | Phase 2 | Proactive caring messages |
| `identity_reinforcement_prompt.md` | Phase 2 | Identity memory reinforcement |

---

## File Index

See [FilesIndex.md](./FilesIndex.md) for the complete listing of every file created or modified across all 4 phases.
