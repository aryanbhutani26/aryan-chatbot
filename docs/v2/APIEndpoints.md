# API Endpoints

## Modified Endpoints

### POST /api/v1/chat/

**File:** `app/api/routes/chat.py`

Processes a chat message through the full LangGraph workflow.

#### Request (unchanged)
```json
{
    "user_message": "Aaj mujhe bahut achha laga",
    "conversation_id": "uuid-or-null"
}
```

#### Response (updated)
```json
{
    "conversation_id": "uuid",
    "assistant_response": "Arrey waah beta! Kya baat hai...",
    "extracted_memories": [
        {
            "category": "Emotional",
            "content": "Sanju expressed feeling happy today.",
            "importance": 5,
            "emotion": "happy",
            "confidence": 0.88
        }
    ],
    "detected_emotion": "happy",
    "conversation_goal": "celebrate",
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
    },
    "input_warnings": []
}
```

#### New Response Fields

| Field | Type | Description |
|---|---|---|
| `node_timings` | `dict[str, float]` | Per-node execution time in milliseconds |
| `input_warnings` | `list[str]` | Warnings from input sanitization |

#### Possible input_warnings values
- `potential_prompt_injection` - Injection pattern detected
- `pii_phone_masked` - Phone number masked
- `pii_email_masked` - Email masked
- `pii_id_masked` - Aadhaar-like number masked
- `input_truncated` - Input exceeded 2000 chars

---

## New Endpoints

### GET /api/v1/dashboard/state/{conversation_id}

**File:** `app/api/routes/dashboard.py`

Returns developer-facing state for a conversation.

#### Response
```json
{
    "conversation_id": "uuid",
    "detected_emotion": "sad",
    "conversation_goal": "comfort",
    "message_count": 15,
    "active_memory_count": 42,
    "total_memory_count": 58,
    "reflection_count": 3,
    "latest_reflection": "Sanju has been dealing with work stress but shows resilience...",
    "timeline_event_count": 8,
    "recent_timeline_events": [
        {
            "event_type": "milestone",
            "title": "Got promoted at work",
            "description": "Sanju received a promotion at her company after 2 years.",
            "importance": 8,
            "created_at": "2026-01-15T10:30:00+00:00"
        }
    ]
}
```

#### Error Response (404)
```json
{
    "detail": {
        "error": {
            "code": "not_found",
            "message": "Conversation not found."
        }
    }
}
```

---

### GET /api/v1/dashboard/graph-info

**File:** `app/api/routes/dashboard.py`

Returns metadata about the compiled LangGraph workflow.

#### Response
```json
{
    "nodes": [
        "sanitize_input",
        "load_conversation",
        "detect_emotion",
        "determine_conversation_goal",
        "retrieve_memories",
        "caring_message",
        "identity_reinforcement",
        "build_prompt",
        "generate_response",
        "validate_response",
        "self_critique",
        "check_emotional_consistency",
        "extract_memories",
        "extract_timeline_events",
        "persist_memories",
        "check_low_confidence_memories",
        "generate_reflection"
    ],
    "edges": [
        {"source": "__start__", "target": "sanitize_input"},
        {"source": "sanitize_input", "target": "load_conversation"},
        {"source": "load_conversation", "target": "detect_emotion"},
        {"source": "detect_emotion", "target": "determine_conversation_goal"},
        {"source": "determine_conversation_goal", "target": "retrieve_memories"},
        {"source": "retrieve_memories", "target": "caring_message"},
        {"source": "caring_message", "target": "identity_reinforcement"},
        {"source": "identity_reinforcement", "target": "build_prompt"},
        {"source": "build_prompt", "target": "generate_response"},
        {"source": "generate_response", "target": "validate_response"},
        {"source": "validate_response", "target": "self_critique"},
        {"source": "self_critique", "target": "check_emotional_consistency"},
        {"source": "check_emotional_consistency", "target": "extract_memories"},
        {"source": "extract_memories", "target": "extract_timeline_events"},
        {"source": "extract_timeline_events", "target": "persist_memories"},
        {"source": "persist_memories", "target": "check_low_confidence_memories"},
        {"source": "check_low_confidence_memories", "target": "generate_reflection"},
        {"source": "check_low_confidence_memories", "target": "__end__"},
        {"source": "generate_reflection", "target": "__end__"}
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

---

### GET /api/v1/dashboard/memory-stats

**File:** `app/api/routes/dashboard.py`

Returns aggregate memory statistics.

#### Response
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

## Router Registration

**File:** `app/api/routes/router.py`

Dashboard router is registered alongside existing routers:
```python
from app.api.routes.dashboard import router as dashboard_router
app.include_router(dashboard_router, prefix="/api/v1/dashboard", tags=["dashboard"])
```

---

## Pydantic Schemas

**File:** `app/schemas/api.py`

### Updated: ChatResponse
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

### New: DeveloperStateResponse
```python
class DeveloperStateResponse(BaseModel):
    conversation_id: uuid.UUID | None = None
    detected_emotion: str | None = None
    conversation_goal: str | None = None
    message_count: int = 0
    active_memory_count: int = 0
    total_memory_count: int = 0
    reflection_count: int = 0
    latest_reflection: str | None = None
    timeline_event_count: int = 0
    recent_timeline_events: list[dict[str, Any]] = []
```

### Updated: MemoryResponse
```python
class MemoryResponse(BaseModel):
    # ... existing fields ...
    emotion: str | None = None        # NEW
    confidence: float = 0.8           # NEW
    status: str = "active"            # NEW
```

### Updated: ReflectionResponse
```python
class ReflectionResponse(BaseModel):
    # ... existing fields ...
    reflection_type: str = "summary"  # NEW
```

### New: TimelineEventResponse
```python
class TimelineEventResponse(BaseModel):
    id: uuid.UUID
    conversation_id: uuid.UUID | None = None
    event_type: str
    title: str
    description: str
    person_involved: str | None = None
    event_date: str | None = None
    importance: int
    emotion: str | None = None
    created_at: datetime
```
