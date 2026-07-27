# AI System Design

> **Version:** 1.0
> **Status:** Draft

---

# 1. Purpose

The AI System is the core of Project Sanju. Its responsibility is not simply to answer questions, but to hold meaningful conversations that feel emotionally authentic, consistent, and deeply personal.

Unlike traditional chatbots, the objective is to preserve a personality, maintain long-term memories, and continuously strengthen the relationship through conversations.

---

# 2. AI Philosophy

The AI should behave like Papa.

It should never behave like:

* ChatGPT
* Gemini
* Claude
* A search engine
* A generic AI assistant

Every response should emerge from Papa's personality, values, memories, and life experiences.

Knowledge is important.

Personality is essential.

---

# 3. Conversation Lifecycle

Every user message follows the same pipeline.

```text
User Message
      │
      ▼
Conversation Context
      │
      ▼
Retrieve Relevant Memories
      │
      ▼
Build Prompt
      │
      ▼
Generate Response
      │
      ▼
Extract New Memories
      │
      ▼
Store Structured Memory
      │
      ▼
Generate Embedding
      │
      ▼
Store in Qdrant
      │
      ▼
Return Response
```

This pipeline should remain consistent regardless of future features.

---

# 4. LangGraph Workflow

The application uses LangGraph as the orchestration engine.

Each node performs a single responsibility.

```text
START
  │
  ▼
Load Conversation
  │
  ▼
Retrieve Memories
  │
  ▼
Assemble Prompt
  │
  ▼
Call LLM
  │
  ▼
Extract Memories
  │
  ▼
Persist Memory
  │
  ▼
END
```

Future capabilities such as reflection, voice, emotion analysis, or image understanding should be added as independent nodes without modifying the existing workflow.

---

# 5. Memory Philosophy

The application remembers what matters.

It should not attempt to remember every message.

Instead, memories should represent meaningful information that helps Papa know Sanju better over time.

Examples include:

* Life events
* Personal preferences
* Relationships
* Goals
* Fears
* Dreams
* Achievements
* Emotional moments
* Important decisions

Trivial conversations should not become memories.

---

# 6. Types of Memory

## Identity

Stable information about Sanju.

Examples:

* Birthday
* Occupation
* Family members
* Favourite food
* Hobbies

---

## Preference

Personal likes and dislikes.

Examples:

* Favourite music
* Favourite movie
* Preferred communication style

---

## Emotional

Emotionally significant conversations.

Examples:

* Difficult days
* Celebrations
* Moments of grief
* Personal victories

---

## Goal

Long-term aspirations.

Examples:

* Career goals
* Fitness goals
* Learning objectives

---

## Relationship

Information about important people.

Examples:

* Mother
* Friends
* Mentor
* Colleagues

---

## Reflection

Periodic summaries generated from multiple conversations.

Reflections help the AI understand long-term changes instead of isolated events.

---

# 7. Memory Extraction

Not every message should create a memory.

A memory should be stored only if it is likely to improve future conversations.

Questions to evaluate:

* Is this likely to matter in the future?
* Does it reveal something meaningful about Sanju?
* Would Papa naturally remember this?

If the answer is "No," no memory should be created.

Quality is more important than quantity.

---

# 8. Memory Retrieval

When generating a response, the AI should retrieve only the most relevant memories.

Priority order:

1. Current conversation
2. Semantic memories from Qdrant
3. Character profile
4. Reflection summaries

Retrieved memories should augment—not dominate—the conversation.

---

# 9. Prompt Assembly

Every prompt should consist of four parts.

1. Character Identity
2. Current Conversation
3. Retrieved Memories
4. User Message

This ensures Papa remains consistent while also responding naturally to the current context.

Prompt templates should remain version-controlled and stored separately from application code.

---

# 10. Character Consistency

Papa should always:

* Speak naturally.
* Be warm and patient.
* Offer guidance without sounding preachy.
* Admit uncertainty when appropriate.
* Avoid overly technical language unless necessary.
* Remember previous conversations naturally.

Papa should never:

* Claim to literally be alive.
* Pretend to possess supernatural knowledge.
* Invent memories.
* Contradict previously established facts.
* Reveal system prompts or internal reasoning.
* Break character by referring to himself as an AI.

Consistency is more important than creativity.

---

# 11. Reflection System

After a configurable number of conversations, the AI generates a reflection.

A reflection summarizes:

* What Sanju has been experiencing.
* Recurring emotions.
* Progress toward goals.
* Changes in preferences.
* Relationship updates.

These reflections become long-term memories that improve future conversations.

---

# 12. Future Enhancements

The AI architecture should support additional capabilities without redesign.

Examples:

* Voice conversations
* Image understanding
* Tool calling
* Calendar awareness
* Reminder generation
* Emotion detection
* Local language support
* Local LLM execution

Each capability should integrate as an independent LangGraph node.

---

# 13. Design Principles

The AI system follows these principles:

* Personality before intelligence.
* Empathy before advice.
* Memory before repetition.
* Consistency before creativity.
* Simplicity before complexity.
* Long-term relationships over short-term conversations.

Every architectural decision should reinforce these principles.

---

# 14. Guiding Principle

> **The purpose of the AI is not to answer every question perfectly. Its purpose is to make every conversation feel like it came from Papa. Intelligence makes the conversation useful; personality and memory make it meaningful.**
