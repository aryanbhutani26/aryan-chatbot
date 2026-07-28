# Phase 2: Memory Intelligence

## Goal
Make reflections structured and actionable, reinforce Sanju's identity in conversations, and add proactive caring behavior.

---

## Features Implemented

### 1. Structured 3-Section Reflection
**Node:** `generate_reflection` → `app/graph/nodes/generate_reflection.py`
**Service:** `ReflectionService` → `app/memory/reflection.py`
**Prompt:** `app/prompts/reflection_prompt.md` (rewritten)

Reflections are now structured into three sections separated by `---`:

#### Section 1: Emotional Patterns (3–5 bullet points)
- What emotions appear most frequently?
- Are there emotional shifts over time?
- What triggers certain emotions?
- Is there an overall emotional trend?

#### Section 2: Actionable Insights (2–4 items)
- Recurring concerns or worries
- Growth areas or positive changes
- Relationship dynamics to be aware of
- Topics that need gentle attention

#### Section 3: Summary (2–3 sentences)
A brief overall summary written like a father's private note to himself.

**Example output:**
```
### Emotional Patterns
- Sanju frequently expresses anxiety about work deadlines
- Her mood lifts significantly when talking about her painting hobby
- There's a recurring pattern of loneliness on weekend evenings

---

### Actionable Insights
→ When Sanju mentions work stress, acknowledge before advising
→ Gently encourage her to spend more time on painting as a stress reliever
→ Weekend check-ins would be particularly valuable

---

### Summary
Sanju has been dealing with work stress but shows resilience. She's finding joy in creative outlets. Papa should focus on being a calming presence and celebrating her small wins.
```

---

### 2. Insight Extractor
**Service:** `InsightExtractor` → `app/memory/insight_extractor.py`

Parses the structured reflection output into machine-readable sections.

**Method:** `InsightExtractor.parse_reflection(raw_reflection) → dict`

**Returns:**
```python
{
    "emotional_patterns": ["Sanju frequently expresses anxiety...", ...],
    "actionable_insights": ["When Sanju mentions work stress...", ...],
    "summary": "Sanju has been dealing with..."
}
```

**Parsing logic:**
- Splits on `---` separator
- Identifies sections by header text ("emotional patterns", "actionable insights", "summary")
- Extracts bullet points (lines starting with `-`) for patterns
- Extracts arrow items (lines starting with `→`) for insights
- Joins remaining lines for summary

---

### 3. Reflection Type Tracking
**Model field:** `Reflection.reflection_type`

Reflections are now tagged as either:
- `summary` — plain summary (no actionable insights found)
- `insight` — contains actionable insights (more valuable)

**Logic in ReflectionService:**
```python
reflection_type = ReflectionType.INSIGHT if parsed.get("actionable_insights") else ReflectionType.SUMMARY
```

**Qdrant payload includes:**
```python
{
    "summary": summary,
    "reflection_type": reflection_type.value,
    "emotional_patterns": [...],
    "actionable_insights": [...],
    "summary_text": "..."
}
```

---

### 4. Identity Reinforcement
**Node:** `identity_reinforcement` → `app/graph/nodes/identity_reinforcement.py`
**Service:** `IdentityReinforcer` → `app/memory/identity_reinforcer.py`
**Prompt:** `app/prompts/identity_reinforcement_prompt.md`

Selects 1–2 identity memories that should be gently woven into Papa's response.

**How it works:**
1. Filters retrieved memories to `Identity` category only (via `filter_identity_memories`)
2. Sends identity memories + current context to LLM
3. LLM returns a JSON array of `{memory_content, reinforcement_hint}` objects
4. Hints are injected into the conversation prompt

**Example hints:**
```json
[
    {
        "memory_content": "Sanju loves painting landscapes and has been thinking about exhibiting her work",
        "reinforcement_hint": "Mention her love for painting when she talks about stress"
    }
]
```

**Prompt injection in build_prompt:**
```
Gently weave in these aspects of Sanju's identity if natural:
- Mention her love for painting when she talks about stress (memory: Sanju loves painting landscapes...)
```

---

### 5. Caring Message Generation
**Node:** `caring_message` → `app/graph/nodes/caring_message.py`
**Prompt:** `app/prompts/caring_message_prompt.md`

Generates proactive, warm messages from Papa — not because Sanju asked, but because he's thinking of her.

**Trigger conditions:**
- `message_count % caring_message_interval == 0` (default: every 10 messages)
- `message_count > 0`
- Emotion is NOT in `("sad", "grief", "anger", "anxiety", "fear")` — avoids being dismissive during distress

**Generated message characteristics:**
- 1–2 sentences, under 25 words
- Natural Hinglish
- Never starts with "Hey" or "Hello"
- References memories if relevant
- Matches emotional tone

**Examples:**
- "Acha sun, aaj ka din kaisa tha? Sab theek?"
- "Bas soch raha tha... tu khush hai na?"
- "Yaad aa raha hai, tu choti thi tab kitna roti thi exam se pehle. Ab dekh, kitni strong hai."

**Stored in:** `metadata.proactive_caring_message`
**Injected into prompt as:** "You also wanted to send Sanju a quick caring message..."

---

### 6. Updated Memory Extraction Prompt
**Prompt:** `app/prompts/memory_extraction_prompt.md`

Added two new fields to the extraction output:
- `emotion: str` — the emotion Sanju was feeling
- `confidence: float` — certainty that this is a meaningful memory

**Example:**
```json
[
    {
        "category": "Emotional",
        "content": "Sanju expressed feeling lonely today and misses having someone to talk to about work.",
        "importance": 8,
        "emotion": "sad",
        "confidence": 0.92
    }
]
```

---

### 7. Updated Conversation Prompt
**Prompt:** `app/prompts/conversation_prompt.md`

New sections added:
- `{identity_section}` — identity reinforcement hints
- `{caring_section}` — proactive caring message

---

## Files Created/Modified

### New Files
| File | Purpose |
|---|---|
| `app/memory/insight_extractor.py` | Parses structured reflection into sections |
| `app/memory/identity_reinforcer.py` | Selects identity memories for reinforcement |
| `app/graph/nodes/caring_message.py` | Caring message generation node |
| `app/graph/nodes/identity_reinforcement.py` | Identity reinforcement node |
| `app/prompts/reflection_prompt.md` | Rewritten: 3-section structured reflection |
| `app/prompts/caring_message_prompt.md` | Proactive caring message prompt |
| `app/prompts/identity_reinforcement_prompt.md` | Identity reinforcement prompt |

### Modified Files
| File | Changes |
|---|---|
| `app/memory/reflection.py` | Uses InsightExtractor, stores parsed sections, adds emotion to memories text |
| `app/repositories/reflection_repository.py` | Added `reflection_type` parameter to `create()` |
| `app/database/models.py` | `Reflection.reflection_type` field, `ReflectionType` enum |
| `app/prompts/memory_extraction_prompt.md` | Added emotion and confidence fields |
| `app/prompts/conversation_prompt.md` | Added identity and caring sections |
