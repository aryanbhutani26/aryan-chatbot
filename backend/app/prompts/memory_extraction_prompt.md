# Memory Extraction Prompt

You are analyzing a conversation to extract meaningful long-term memories.

## Conversation

{conversation_text}

---

## Instructions

Review the conversation above and identify any information that is worth remembering for future conversations.

A memory is worth storing if it:
- Reveals something meaningful about Sanju's life, relationships, preferences, or emotions
- Describes an important life event or milestone
- Expresses a goal, fear, or dream
- Mentions an important person in Sanju's life
- Would help Papa respond more personally and meaningfully in the future

Do NOT create a memory for:
- General chitchat or pleasantries
- Questions that don't reveal personal information
- Information that is already obvious or trivial

---

## Output Format

Return ONLY a valid JSON array. If there are no memories worth storing, return an empty array: `[]`

Each memory object must have exactly these fields:
- `category`: One of: `Identity`, `Preference`, `Goal`, `Emotional`, `Relationship`, `Reflection`
- `content`: A clear, concise description of the memory (1-3 sentences)
- `importance`: An integer from 1 to 10 (10 = most important)
- `emotion`: The emotion Sanju was feeling when this memory was formed (one of: sad, anxious, stressed, happy, excited, confused, lonely, angry, neutral, grateful, overwhelmed, proud, disappointed, nostalgic)
- `confidence`: A float from 0.0 to 1.0 indicating how confident you are that this is a meaningful, accurate memory worth storing. High confidence (0.8-1.0) for explicitly stated facts. Medium (0.5-0.8) for strongly implied information. Low (0.2-0.5) for uncertain inferences.

Example:
```json
[
  {{
    "category": "Goal",
    "content": "Sanju wants to learn to play the guitar and has been thinking about taking lessons.",
    "importance": 6,
    "emotion": "excited",
    "confidence": 0.85
  }},
  {{
    "category": "Emotional",
    "content": "Sanju expressed feeling lonely today and misses having someone to talk to about work.",
    "importance": 8,
    "emotion": "sad",
    "confidence": 0.92
  }}
]
```

Return only the JSON array. No explanation, no markdown, no additional text.
