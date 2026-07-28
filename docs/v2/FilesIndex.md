# Files Index — Complete Listing

Every file created or modified across all 4 phases of the v2 upgrade.

---

## New Files (33 total)

### Graph Nodes (8 new)
| File | Phase | Purpose |
|---|---|---|
| `app/graph/nodes/sanitize_input.py` | 4 | Input sanitization node |
| `app/graph/nodes/detect_emotion.py` | 1 | 14-emotion detection node |
| `app/graph/nodes/determine_conversation_goal.py` | 1 | 7-goal detection with shift re-evaluation |
| `app/graph/nodes/self_critique.py` | 1 | Behavioral self-adjustment node |
| `app/graph/nodes/check_emotional_consistency.py` | 1 | Response-emotion validation node |
| `app/graph/nodes/extract_timeline_events.py` | 1 | Life event extraction node |
| `app/graph/nodes/check_low_confidence_memories.py` | 1 | Low-confidence flagging node |
| `app/graph/nodes/caring_message.py` | 2 | Proactive caring message node |
| `app/graph/nodes/identity_reinforcement.py` | 2 | Identity memory reinforcement node |
| `app/graph/nodes/validate_response.py` | 4 | Response tone/character validation node |

### Memory Services (7 new)
| File | Phase | Purpose |
|---|---|---|
| `app/memory/emotion_detector.py` | 1 | LLM-based emotion detection |
| `app/memory/conversation_goal_detector.py` | 1 | LLM-based goal detection |
| `app/memory/emotional_consistency_checker.py` | 1 | Response-emotion consistency check |
| `app/memory/timeline_extractor.py` | 1 | Life event extraction from conversations |
| `app/memory/insight_extractor.py` | 2 | Parses structured reflection into sections |
| `app/memory/identity_reinforcer.py` | 2 | Selects identity memories for reinforcement |

### Safety (2 new)
| File | Phase | Purpose |
|---|---|---|
| `app/safety/input_sanitizer.py` | 4 | PII masking, injection detection, truncation |
| `app/safety/response_validator.py` | 4 | Robotic/formal tone, length, emoji checks |

### Repositories (1 new)
| File | Phase | Purpose |
|---|---|---|
| `app/repositories/timeline_repository.py` | 1 | Timeline event data access |

### API Routes (1 new)
| File | Phase | Purpose |
|---|---|---|
| `app/api/routes/dashboard.py` | 4 | 3 developer dashboard endpoints |

### Prompts (5 new)
| File | Phase | Purpose |
|---|---|---|
| `app/prompts/emotion_detection_prompt.md` | 1 | 14-emotion detection |
| `app/prompts/conversation_goal_detection_prompt.md` | 1 | 7-goal detection |
| `app/prompts/self_critique_prompt.md` | 1 | Behavioral self-adjustment |
| `app/prompts/emotional_consistency_check_prompt.md` | 1 | Response-emotion validation |
| `app/prompts/timeline_extraction_prompt.md` | 1 | Life event extraction |
| `app/prompts/caring_message_prompt.md` | 2 | Proactive caring messages |
| `app/prompts/identity_reinforcement_prompt.md` | 2 | Identity memory reinforcement |

### Database (1 new)
| File | Phase | Purpose |
|---|---|---|
| `app/database/migrations/versions/b3c7d8e9f012_phase1_emotional_foundation.py` | 1 | All schema changes |

### Frontend (2 new)
| File | Phase | Purpose |
|---|---|---|
| `frontend/.env.local` | 4 | API URL config |
| `frontend/.env.example` | 4 | API URL example |

### Documentation (10 new)
| File | Purpose |
|---|---|
| `docs/v2/README.md` | Overview of all 4 phases |
| `docs/v2/Phase1-EmotionalFoundation.md` | Phase 1 detailed docs |
| `docs/v2/Phase2-MemoryIntelligence.md` | Phase 2 detailed docs |
| `docs/v2/Phase3-AdvancedIntelligence.md` | Phase 3 detailed docs |
| `docs/v2/Phase4-SafetyAndDashboard.md` | Phase 4 detailed docs |
| `docs/v2/GraphFlow.md` | Complete graph wiring |
| `docs/v2/DatabaseSchema.md` | All schema changes |
| `docs/v2/APIEndpoints.md` | All API changes |
| `docs/v2/Configuration.md` | All config settings |
| `docs/v2/FilesIndex.md` | This file |

---

## Modified Files (21 total)

### Graph Core (4 modified)
| File | Phase | Changes |
|---|---|---|
| `app/graph/state.py` | 1/3 | Added `detected_emotion`, `previous_emotion`, `conversation_goal`, `timeline_context`, `new_timeline_events`, `emotion_history`, `identity_reinforcement_hints`, `metadata` |
| `app/graph/builder.py` | 1/4 | Registered 8 new nodes, added `wrap_node()` timing wrapper |
| `app/graph/edges.py` | 1/4 | Wired all 17 nodes, added conditional edge for reflection |
| `app/graph/nodes/build_prompt.py` | 1/2/3 | Injects emotion arc, timeline, identity hints, caring message, self-critique, clarification |
| `app/graph/nodes/load_conversation.py` | 3 | Added timeline loading, emotion history building, returns 6 fields |
| `app/graph/nodes/detect_emotion.py` | 3 | Appends to emotion_history arc |
| `app/graph/nodes/determine_conversation_goal.py` | 3 | Added significant shift detection and re-evaluation |

### Memory Services (4 modified)
| File | Phase | Changes |
|---|---|---|
| `app/memory/extractor.py` | 1 | Added `emotion` and `confidence` to extraction output |
| `app/memory/scorer.py` | 1 | Added confidence factor to scoring |
| `app/memory/manager.py` | 1 | Added deduplication, emotion/confidence, expiry, archive_expired |
| `app/memory/retriever.py` | 1 | Added active-only filtering, expiry filtering |
| `app/memory/reflection.py` | 2 | Uses InsightExtractor, stores parsed sections, adds emotion to memories text |

### Repositories (3 modified)
| File | Phase | Changes |
|---|---|---|
| `app/repositories/memory_repository.py` | 1 | Added emotion, confidence, status, expires_at, superseded_by fields |
| `app/repositories/conversation_repository.py` | 1 | Added update_emotion, update_goal, increment_message_count |
| `app/repositories/reflection_repository.py` | 2 | Added reflection_type parameter |

### Database (2 modified)
| File | Phase | Changes |
|---|---|---|
| `app/database/models.py` | 1 | Added fields to Conversation/Memory/Reflection, new TimelineEvent model, MemoryStatus/ReflectionType enums |
| `app/database/migrations/env.py` | 1 | Added TimelineEvent import |

### Prompts (2 modified)
| File | Phase | Changes |
|---|---|---|
| `app/prompts/memory_extraction_prompt.md` | 1/2 | Added emotion and confidence fields |
| `app/prompts/conversation_prompt.md` | 1/2/3 | Added emotion arc, timeline, identity, caring sections |
| `app/prompts/reflection_prompt.md` | 2 | Rewritten: 3-section structured reflection |

### API (3 modified)
| File | Phase | Changes |
|---|---|---|
| `app/schemas/api.py` | 1/4 | Added node_timings, input_warnings, DeveloperStateResponse, TimelineEventResponse, updated MemoryResponse/ReflectionResponse |
| `app/api/routes/chat.py` | 4 | Returns node_timings and input_warnings |
| `app/api/routes/router.py` | 4 | Registered dashboard router |

### Config (1 modified)
| File | Phase | Changes |
|---|---|---|
| `app/core/config.py` | 1 | Added memory_decay_days_per_importance, caring/self_critique intervals, max_emotion_regen_attempts |

### Frontend (1 modified)
| File | Phase | Changes |
|---|---|---|
| `frontend/types/index.ts` | 4 | Updated ChatResponse, added DeveloperState, MemoryStats, GraphInfo interfaces |
