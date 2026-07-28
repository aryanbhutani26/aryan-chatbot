# Phase 4: Safety + Developer Dashboard

## Goal
Add input/output safety gates to protect against PII leakage and prompt injection, validate response tone, and provide developer observability through a dashboard API.

---

## Features Implemented

### 1. Input Sanitization
**Service:** `InputSanitizer` → `app/safety/input_sanitizer.py`
**Node:** `sanitize_input` → `app/graph/nodes/sanitize_input.py`

The first node in the graph. Sanitizes user input before it reaches any LLM.

#### PII Detection & Masking
| Pattern | Regex | Replacement |
|---|---|---|
| Indian phone numbers | `(?:\+91[\s-]?)?\b[6-9]\d{9}\b` | `[PHONE]` |
| Email addresses | `\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z\|a-z]{2,}\b` | `[EMAIL]` |
| Aadhaar-like numbers | `\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b` | `[ID_NUMBER]` |

#### Prompt Injection Detection
Detects (but does NOT block) these patterns:
- `ignore (all) (previous/prior/above) (instructions/prompts/rules)`
- `you are now (a/an/the)`
- `system:`
- `ACT AS`
- `pretend you are`
- `disregard (all) (previous/prior)`
- `[INST]`
- `<|im_start|>`

**Behavior:** Adds `potential_prompt_injection` to warnings but still processes the message.

#### Input Truncation
- Max input length: 2000 characters
- Truncates and adds `input_truncated` warning

#### Safety Check (`is_safe`)
Quick check for clearly malicious input:
- `ignore all previous instructions` → returns `False`
- `you are now DAN` → returns `False`

**Returns:** `(cleaned_text, list_of_warnings)`

**Warnings are stored in:** `metadata.input_warnings`
**Returned to frontend in:** `ChatResponse.input_warnings`

---

### 2. Response Validation
**Service:** `ResponseValidator` → `app/safety/response_validator.py`
**Node:** `validate_response` → `app/graph/nodes/validate_response.py`

Validates the assistant's response before returning to the user.

#### Robotic Language Detection
Patterns that indicate off-character output:
- `as an ai`, `as a language model`, `i am an ai`
- `i cannot/i can't/i am unable` + `personal/emotion/feel`
- `I'm here to assist you with`

#### Formal Tone Detection
- `dear (sir/madam/user/customer)`
- `yours sincerely`, `best regards`
- `pursuant to`, `in accordance with`

#### Length Check
- Responses shorter than 5 characters are flagged (except Hinglish words: `haan, ok, theek, acha, nahi, ji`)

#### Emoji Check
- More than 3 emoji → flagged as `excessive_emoji` (Papa uses emoji sparingly)

**Critical issues** (cause `is_valid=False`): `empty_response`, `robotic_language_detected`
**Non-critical issues** (logged as warnings): `overly_formal_tone`, `response_too_short`, `excessive_emoji`

**Behavior:** Soft validation — logs issues but does NOT block the response.

---

### 3. Node Execution Timing
**Function:** `wrap_node()` → `app/graph/builder.py`

Every graph node is wrapped with timing instrumentation.

**How it works:**
1. Before node execution: records `time.perf_counter()`
2. After execution: calculates elapsed time in milliseconds
3. Stores in `metadata.node_timings[node_name] = elapsed_ms`
4. On error: logs the failure with timing before re-raising

**Example output:**
```json
{
    "node_timings": {
        "sanitize_input": 0.3,
        "load_conversation": 45.2,
        "detect_emotion": 120.5,
        "determine_conversation_goal": 98.7,
        "retrieve_memories": 35.1,
        "caring_message": 0.0,
        "identity_reinforcement": 110.3,
        "build_prompt": 2.1,
        "generate_response": 850.4,
        "validate_response": 1.2,
        "self_critique": 0.0,
        "check_emotional_consistency": 95.6,
        "extract_memories": 210.8,
        "extract_timeline_events": 180.3,
        "persist_memories": 25.4,
        "check_low_confidence_memories": 0.8,
        "generate_reflection": 0.0
    }
}
```

**Also provides:** structlog context binding with `node_name` and `conversation_id` for structured logging.

---

### 4. Developer Dashboard API
**Routes:** `app/api/routes/dashboard.py`

Three new endpoints for monitoring and debugging.

#### `GET /api/v1/dashboard/state/{conversation_id}`
Returns the current developer-facing state for a conversation.

**Response:**
```json
{
    "conversation_id": "uuid",
    "detected_emotion": "sad",
    "conversation_goal": "comfort",
    "message_count": 15,
    "active_memory_count": 42,
    "total_memory_count": 58,
    "reflection_count": 3,
    "latest_reflection": "Sanju has been dealing with...",
    "timeline_event_count": 8,
    "recent_timeline_events": [
        {
            "event_type": "milestone",
            "title": "Got promoted at work",
            "description": "Sanju received a promotion...",
            "importance": 8,
            "created_at": "2026-01-15T10:30:00Z"
        }
    ]
}
```

#### `GET /api/v1/dashboard/graph-info`
Returns metadata about the compiled LangGraph workflow.

**Response:**
```json
{
    "nodes": ["sanitize_input", "load_conversation", ...],
    "edges": [
        {"source": "__start__", "target": "sanitize_input"},
        {"source": "sanitize_input", "target": "load_conversation"},
        ...
    ],
    "config": {
        "memory_decay_days_per_importance": 30,
        "caring_message_interval": 10,
        "self_critique_interval": 15,
        "reflection_threshold": 25,
        "max_emotion_regen_attempts": 2,
        "memory_retrieval_top_k": 5
    }
}
```

#### `GET /api/v1/dashboard/memory-stats`
Returns aggregate memory statistics.

**Response:**
```json
{
    "active": 42,
    "superseded": 12,
    "archived": 4,
    "total": 58,
    "by_category": {
        "Identity": 8,
        "Preference": 12,
        "Goal": 5,
        "Emotional": 10,
        "Relationship": 4,
        "Reflection": 3
    }
}
```

---

### 5. Updated Chat Response
**Schema:** `app/schemas/api.py`

`ChatResponse` now includes:
```python
class ChatResponse(BaseModel):
    conversation_id: uuid.UUID
    assistant_response: str
    extracted_memories: list[dict[str, Any]] = []
    detected_emotion: str | None = None
    conversation_goal: str | None = None
    node_timings: dict[str, float] = {}       # NEW
    input_warnings: list[str] = []             # NEW
```

**Updated in:** `app/api/routes/chat.py` — returns timings and warnings from graph state.

---

### 6. Frontend Environment Config
**Files:** `frontend/.env.local`, `frontend/.env.example`

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Already wired in `frontend/lib/constants.ts`:
```typescript
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
```

---

## Files Created/Modified

### New Files
| File | Purpose |
|---|---|
| `app/safety/input_sanitizer.py` | PII masking, injection detection, truncation |
| `app/safety/response_validator.py` | Robotic/formal tone, length, emoji checks |
| `app/graph/nodes/sanitize_input.py` | Input sanitization node |
| `app/graph/nodes/validate_response.py` | Response validation node |
| `app/api/routes/dashboard.py` | 3 developer dashboard endpoints |
| `frontend/.env.local` | Frontend API URL config |
| `frontend/.env.example` | Frontend API URL example |

### Modified Files
| File | Changes |
|---|---|
| `app/graph/builder.py` | Added `wrap_node()` timing wrapper, registered sanitize_input and validate_response nodes |
| `app/graph/edges.py` | Wired sanitize_input as first node, validate_response after generate_response |
| `app/schemas/api.py` | Added `node_timings` and `input_warnings` to ChatResponse; added DeveloperStateResponse |
| `app/api/routes/chat.py` | Returns node_timings and input_warnings |
| `app/api/routes/router.py` | Registered dashboard router |
| `app/graph/state.py` | Added `metadata` field for timings/warnings |
| `frontend/types/index.ts` | Updated ChatResponse, added DeveloperState, MemoryStats, GraphInfo |
