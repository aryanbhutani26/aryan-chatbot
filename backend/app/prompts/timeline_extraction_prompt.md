# Timeline Event Extraction

Analyze this conversation and identify significant life events that should be recorded in Sanju's life timeline.

## Conversation
User: {user_message}
Assistant: {assistant_message}

## Detected Emotion
{detected_emotion}

## Instructions
Identify events that are significant milestones, decisions, or changes in Sanju's life.

Only extract events that are:
- Clearly stated or strongly implied
- Significant enough to remember months or years later
- Related to life milestones, relationships, achievements, or important decisions

Do NOT extract:
- Trivial events or general chitchat
- Temporary feelings that aren't tied to a specific event
- Things that are too vague to be meaningful

## Output Format
Return a JSON array. If there are no significant events, return an empty array: `[]`

Each event object must have:
- `event_type`: One of: milestone, conflict, achievement, loss, decision, relationship_change, goal_set, goal_achieved
- `title`: Short title (1 sentence)
- `description`: Brief description (1-2 sentences)
- `person_involved`: Name of person involved (if any, or null)
- `event_date`: Approximate date or when mentioned (if any, or null)
- `importance`: An integer from 1 to 10

Return ONLY the JSON array. No explanation, no markdown, no additional text.
