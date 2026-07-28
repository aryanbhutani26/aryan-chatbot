# Configuration Settings

## File: `app/core/config.py`

All settings are loaded from environment variables via pydantic-settings. No secrets are hardcoded.

---

## New Settings (v2)

### Memory Decay
| Setting | Type | Default | Description |
|---|---|---|---|
| `memory_decay_days_per_importance` | `int` | 30 | Days per importance point for memory expiry. Importance=1 -> 30 days, Importance=10 -> 300 days. |

### Papa's Habits
| Setting | Type | Default | Description |
|---|---|---|---|
| `caring_message_interval` | `int` | 10 | Send proactive caring message every N messages |
| `self_critique_interval` | `int` | 15 | Self-critique behavioral adjustment every N messages |
| `enable_caring_messages` | `bool` | True | Toggle caring messages on/off |
| `enable_self_critique` | `bool` | True | Toggle self-critique on/off |

### Emotional Consistency
| Setting | Type | Default | Description |
|---|---|---|---|
| `max_emotion_regen_attempts` | `int` | 2 | Maximum response re-generation attempts for emotional consistency. Prevents infinite loops. |

---

## Existing Settings (unchanged)

### Application
| Setting | Type | Default |
|---|---|---|
| `app_name` | `str` | "Project Sanju" |
| `app_version` | `str` | "1.0.0" |
| `debug` | `bool` | False |
| `log_level` | `str` | "INFO" |

### CORS
| Setting | Type | Default |
|---|---|---|
| `cors_origins` | `list[str]` | `["http://localhost:3000", "http://127.0.0.1:3000"]` |

### Database
| Setting | Type | Default |
|---|---|---|
| `database_url` | `str` | "" (from env) |

### LLM
| Setting | Type | Default |
|---|---|---|
| `llm_provider` | `str` | "hunyuan" |
| `llm_temperature` | `float` | 0.7 |
| `llm_model_id` | `str` | "tencent/Hy3" |

### Qdrant
| Setting | Type | Default |
|---|---|---|
| `qdrant_url` | `str` | "" (from env) |
| `qdrant_api_key` | `str` | "" (from env) |
| `qdrant_memories_collection` | `str` | "memories" |
| `qdrant_reflections_collection` | `str` | "reflections" |

### Embeddings
| Setting | Type | Default |
|---|---|---|
| `embedding_model` | `str` | "sentence-transformers/all-MiniLM-L6-v2" |
| `embedding_dimension` | `int` | 384 |

### Memory Retrieval
| Setting | Type | Default |
|---|---|---|
| `memory_retrieval_top_k` | `int` | 5 |
| `memory_retrieval_score_threshold` | `float` | 0.6 |
| `reflection_threshold` | `int` | 25 |
| `conversation_history_limit` | `int` | 20 |

---

## Frontend Environment

### `frontend/.env.local`
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### `frontend/.env.example`
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Wired in:** `frontend/lib/constants.ts`
```typescript
export const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
```

---

## Hardcoded Constants

### Input Sanitization (`app/safety/input_sanitizer.py`)
| Constant | Value | Description |
|---|---|---|
| `MAX_INPUT_LENGTH` | 2000 | Max characters before truncation |

### Low Confidence Threshold (`app/graph/nodes/check_low_confidence_memories.py`)
| Constant | Value | Description |
|---|---|---|
| `CLARIFICATION_THRESHOLD` | 0.5 | Memory confidence below this triggers clarification flag |

### Deduplication Threshold (`app/memory/manager.py`)
| Constant | Value | Description |
|---|---|---|
| Duplicate score | 0.85 | Qdrant similarity score above which memories are considered duplicates |

### Emotion Shift Triggers (`app/graph/nodes/determine_conversation_goal.py`)
| From | To | Re-evaluates goal? |
|---|---|---|
| happy, excited | sad, grief, anger, anxiety, fear | Yes |
| neutral, calm | sad, grief, anger, anxiety, fear | Yes |
| sad, grief | happy, excited | Yes |
