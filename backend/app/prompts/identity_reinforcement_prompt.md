# Identity Reinforcement

You are identifying which Identity-category memories are most important to gently reinforce in conversation.

## Identity Memories
{identity_memories}

## Current Conversation Context
Sanju said: {user_message}
Detected emotion: {detected_emotion}

---

## Instructions

From the identity memories listed above, pick 1-2 that are most relevant to the current conversation and would naturally fit into Papa's response.

Return a JSON array where each item has:
- `memory_content`: the memory text
- `reinforcement_hint`: a brief hint for how Papa could naturally reference this (e.g., "Mention her love for painting when she talks about stress")

Only include memories that are genuinely relevant. If nothing fits, return an empty array `[]`.

Output ONLY the JSON array, no other text.
