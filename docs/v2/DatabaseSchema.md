# Database Schema Changes

## Migration: `b3c7d8e9f012`

**Revision:** `b3c7d8e9f012`
**Revises:** `a6690abbf434`
**Created:** 2026-07-28
**File:** `app/database/migrations/versions/b3c7d8e9f012_phase1_emotional_foundation.py`

Apply with: `alembic upgrade head`

---

## conversations table

### New Columns

| Column | Type | Nullable | Default | Description |
|---|---|---|---|---|
| `current_emotion` | VARCHAR(50) | YES | NULL | Sanju's detected emotional state |
| `emotion_updated_at` | TIMESTAMPTZ | YES | NULL | When emotion was last updated |
| `conversation_goal` | VARCHAR(50) | YES | NULL | Current conversation goal |
| `goal_determined_at` | TIMESTAMPTZ | YES | NULL | When goal was last determined |
| `message_count` | INTEGER | NO | 0 | Running count of messages |

### Existing Columns (unchanged)

| Column | Type | Notes |
|---|---|---|
| `id` | UUID PK | Primary key |
| `title` | VARCHAR(255) | Nullable |
| `summary` | TEXT | Nullable |
| `created_at` | TIMESTAMPTZ | NOT NULL |
| `updated_at` | TIMESTAMPTZ | NOT NULL |

---

## memories table

### New Columns

| Column | Type | Nullable | Default | Description |
|---|---|---|---|---|
| `emotion` | VARCHAR(50) | YES | NULL | Emotion Sanju was feeling when memory formed |
| `confidence` | FLOAT | NO | 0.8 | LLM confidence (0.0-1.0) |
| `expires_at` | TIMESTAMPTZ | YES | NULL | When memory decays (importance x 30 days) |
| `status` | VARCHAR(20) | NO | 'active' | Lifecycle state (active/superseded/archived) |
| `superseded_by` | UUID FK | YES | NULL | ID of memory that superseded this one |

### New Indexes

| Index | Column | Unique |
|---|---|---|
| `ix_memories_status` | `status` | No |
| `ix_memories_superseded_by` | `superseded_by` | No |

### New Foreign Key

| Name | Column | References | On Delete |
|---|---|---|---|
| `fk_memories_superseded_by` | `superseded_by` | `memories.id` | SET NULL |

### Existing Columns (unchanged)

| Column | Type | Notes |
|---|---|---|
| `id` | UUID PK | Primary key |
| `category` | ENUM | Identity/Preference/Goal/Emotional/Relationship/Reflection |
| `content` | TEXT | Memory content |
| `importance` | INTEGER | 1-10 |
| `embedding_id` | UUID | Links to Qdrant vector |
| `created_at` | TIMESTAMPTZ | NOT NULL |
| `updated_at` | TIMESTAMPTZ | NOT NULL |
| `last_referenced_at` | TIMESTAMPTZ | Updated on retrieval |

---

## reflections table

### New Columns

| Column | Type | Nullable | Default | Description |
|---|---|---|---|---|
| `reflection_type` | VARCHAR(20) | NO | 'summary' | Type: summary or insight |

### Existing Columns (unchanged)

| Column | Type | Notes |
|---|---|---|
| `id` | UUID PK | Primary key |
| `summary` | TEXT | Reflection content |
| `generated_at` | TIMESTAMPTZ | NOT NULL |

---

## timeline_events table (NEW)

| Column | Type | Nullable | Default | Indexed | Description |
|---|---|---|---|---|---|
| `id` | UUID PK | NO | uuid4 | No | Primary key |
| `conversation_id` | UUID FK | YES | NULL | Yes | Links to conversations.id |
| `event_type` | VARCHAR(50) | NO | - | Yes | milestone/conflict/achievement/loss/decision/relationship_change/goal_set/goal_achieved |
| `title` | VARCHAR(255) | NO | - | No | Short title |
| `description` | TEXT | NO | - | No | Brief description |
| `person_involved` | VARCHAR(100) | YES | NULL | No | Person involved |
| `event_date` | VARCHAR(50) | YES | NULL | No | Approximate date |
| `importance` | INTEGER | NO | 5 | No | 1-10 |
| `emotion` | VARCHAR(50) | YES | NULL | No | Associated emotion |
| `created_at` | TIMESTAMPTZ | NO | now() | No | Creation timestamp |

### Foreign Keys

| Name | Column | References | On Delete |
|---|---|---|---|
| `timeline_events_conversation_id_fkey` | `conversation_id` | `conversations.id` | SET NULL |

### Indexes

| Index | Column | Unique |
|---|---|---|
| `ix_timeline_events_event_type` | `event_type` | No |
| `ix_timeline_events_conversation_id` | `conversation_id` | No |

---

## Enums

### MemoryStatus (new)
```python
class MemoryStatus(str, enum.Enum):
    ACTIVE = "active"
    SUPERSEDED = "superseded"
    ARCHIVED = "archived"
```

### ReflectionType (new)
```python
class ReflectionType(str, enum.Enum):
    SUMMARY = "summary"
    INSIGHT = "insight"
```

### Existing Enums (unchanged)
- `MessageRole`: user, assistant
- `MemoryCategory`: Identity, Preference, Goal, Emotional, Relationship, Reflection

---

## Downgrade

The migration includes a full `downgrade()` function that:
1. Drops `timeline_events` table and indexes
2. Drops `reflections.reflection_type` column
3. Drops `memories` foreign key, indexes, and new columns
4. Drops `conversations` new columns
