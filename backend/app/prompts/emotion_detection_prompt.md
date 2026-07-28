# Emotion Detection Prompt

You are detecting the emotional state of a person talking to their father.

## Conversation History
{conversation_history}

## Current Message
{user_message}

## Previous Emotional State
{previous_emotion}

## Instructions
Analyze the current message in the context of the conversation.
Determine Sanju's current emotional state.

Consider:
- The words she uses
- The tone and energy of her message
- What she might be feeling underneath the surface
- How the conversation has been flowing

Possible emotions (pick exactly ONE):
- sad
- anxious
- stressed
- happy
- excited
- confused
- lonely
- angry
- neutral
- grateful
- overwhelmed
- proud
- disappointed
- nostalgic

Return ONLY the single emotion label in lowercase. No explanation, no punctuation, no quotation marks.
