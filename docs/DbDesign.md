# Database Design

> **Version:** 1.0
> **Status:** Draft

---

# 1. Purpose

Project Sanju uses a hybrid storage architecture.

Each storage system has a clearly defined responsibility.

* **Supabase PostgreSQL** stores all structured and relational data.
* **Qdrant** stores vector embeddings for semantic retrieval.

This separation keeps the system simple, scalable, and easy to maintain.

---

# 2. Storage Responsibilities

| Storage             | Responsibility                       |
| ------------------- | ------------------------------------ |
| Supabase PostgreSQL | Structured application data          |
| Qdrant              | Semantic search and memory retrieval |

Supabase is always the source of truth.

Qdrant should never contain business-critical data that cannot be reconstructed from PostgreSQL.

---

# 3. Database Schema

The relational database consists of four primary entities.

```text
Conversation
      │
      │ 1 : N
      ▼
Message
      │
      │
      ▼
Memory
      │
      ▼
Reflection
```

The schema intentionally remains small for V1.

---

# 4. Conversations

Represents a single chat session between Sanju and Papa.

## Responsibilities

* Organize chat history
* Store conversation summaries
* Track creation and update times

## Fields

| Field      | Type      | Description                |
| ---------- | --------- | -------------------------- |
| id         | UUID      | Primary key                |
| title      | String    | Conversation title         |
| summary    | Text      | Short conversation summary |
| created_at | Timestamp | Creation timestamp         |
| updated_at | Timestamp | Last activity timestamp    |

---

# 5. Messages

Stores every exchanged message.

Each message belongs to one conversation.

## Fields

| Field           | Type      | Description         |
| --------------- | --------- | ------------------- |
| id              | UUID      | Primary key         |
| conversation_id | UUID      | Parent conversation |
| role            | Enum      | user / assistant    |
| content         | Text      | Message content     |
| created_at      | Timestamp | Message timestamp   |

Messages are immutable once stored.

---

# 6. Memories

Stores structured long-term memories extracted from conversations.

Unlike messages, memories represent knowledge that should persist across future conversations.

## Fields

| Field              | Type      | Description                                                     |
| ------------------ | --------- | --------------------------------------------------------------- |
| id                 | UUID      | Primary key                                                     |
| category           | Enum      | Identity, Preference, Goal, Emotional, Relationship, Reflection |
| content            | Text      | Structured memory                                               |
| importance         | Integer   | Importance score (1–10)                                        |
| embedding_id       | UUID      | Corresponding vector in Qdrant                                  |
| created_at         | Timestamp | Creation timestamp                                              |
| updated_at         | Timestamp | Last update timestamp                                           |
| last_referenced_at | Timestamp | Last retrieval time                                             |

---

# 7. Reflections

Stores summaries generated after multiple conversations.

Reflections help Papa understand long-term trends instead of isolated events.

## Fields

| Field        | Type      | Description          |
| ------------ | --------- | -------------------- |
| id           | UUID      | Primary key          |
| summary      | Text      | Reflection summary   |
| generated_at | Timestamp | Generation timestamp |

---

# 8. Qdrant Collections

Qdrant stores only embeddings.

The application should never query Qdrant for structured information.

## Collection: memories

Contains embeddings for every stored memory.

Payload:

```json
{
    "memory_id": "...",
    "category": "...",
    "importance": 8
}
```

---

## Collection: reflections

Stores embeddings for reflection summaries.

These provide long-term contextual retrieval.

---

# 9. Data Flow

Whenever a meaningful memory is identified, the following sequence occurs:

```text
Conversation
      │
      ▼
Memory Extraction
      │
      ▼
Store Structured Memory (Supabase)
      │
      ▼
Generate Embedding
      │
      ▼
Store Vector (Qdrant)
      │
      ▼
Link embedding_id
```

This ensures that every semantic memory has a structured representation.

---

# 10. Design Decisions

### Why PostgreSQL?

* Reliable relational storage
* Strong querying capabilities
* Easy migrations
* Excellent Python ecosystem

---

### Why Qdrant?

* Fast semantic retrieval
* Metadata filtering
* Native LangChain support
* Independent scaling

---

### Why Separate Structured Data and Embeddings?

Structured data changes over time.

Embeddings exist only to improve retrieval.

Keeping them separate prevents duplication and allows embeddings to be regenerated whenever the embedding model changes.

---

# 11. Future Expansion

The schema is intentionally minimal.

Future versions may introduce additional entities such as:

* Character Profiles
* Voice Memories
* Image Memories
* Calendar Events
* Conversation Attachments
* Reminder Tasks

These additions should extend the schema rather than replace the existing design.

---

# 12. Guiding Principle

> **The database should preserve facts, not conversations. Conversations generate memories, and memories are what make future conversations meaningful.**

# LangGraph Workflow

> **Version:** 1.0
> **Status:** Draft

---

# 1. Purpose

LangGraph is the orchestration engine of Project Sanju.

It coordinates every stage of a conversation, ensuring that memory retrieval, prompt construction, language model interaction, and memory persistence occur in a predictable and maintainable workflow.

Rather than embedding business logic inside API routes or services, the complete conversational lifecycle is represented as a graph of independent nodes.

Each node has a single responsibility.

---

# 2. Design Philosophy

The graph should be:

* Deterministic
* Modular
* Observable
* Easy to extend
* Easy to test

Each node receives a shared state, performs one task, updates the state, and passes execution to the next node.

Nodes should never directly invoke each other.

The graph controls the execution flow.

---

# 3. Workflow Overview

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
Build Prompt
   │
   ▼
Generate Response
   │
   ▼
Extract Memories
   │
   ▼
Persist Memories
   │
   ▼
Generate Reflection (Conditional)
   │
   ▼
END
```

This workflow represents the complete lifecycle of a single conversation turn.

---

# 4. Graph State

The graph operates on a shared state object.

The state should contain all information required throughout the execution of a conversation.

## Suggested State

```text
conversation_id

user_message

conversation_history

retrieved_memories

reflection_summary

system_prompt

final_prompt

assistant_response

new_memories

metadata
```

The state should evolve as it passes through each node.

---

# 5. Node Responsibilities

## Load Conversation

### Purpose

Load recent conversation history from PostgreSQL.

### Input

* conversation_id

### Output

* recent messages
* conversation metadata

---

## Retrieve Memories

### Purpose

Retrieve the most relevant long-term memories using semantic search.

Responsibilities:

* Generate embedding for the user message
* Query Qdrant
* Rank retrieved memories
* Return the most relevant results

Only high-confidence memories should be returned.

---

## Build Prompt

### Purpose

Construct the final prompt sent to the language model.

The prompt should include:

* Papa's character profile
* Relevant memories
* Reflection summary (if available)
* Recent conversation history
* Current user message

Prompt templates should be loaded from Markdown files rather than embedded in code.

---

## Generate Response

### Purpose

Call the language model.

Responsibilities:

* Send prompt
* Stream response
* Handle API failures
* Return assistant response

No formatting or memory extraction occurs here.

---

## Extract Memories

### Purpose

Determine whether the conversation contains information worth remembering.

Responsibilities:

* Identify candidate memories
* Categorize them
* Assign importance
* Remove duplicates
* Detect updates to existing memories

Only meaningful information should become long-term memory.

---

## Persist Memories

### Purpose

Store extracted memories.

Responsibilities:

* Save structured memory to PostgreSQL
* Generate embedding
* Store vector in Qdrant
* Link embedding with memory record

Both operations should be treated as one logical transaction.

---

## Generate Reflection

### Purpose

Generate long-term reflections after a configurable number of conversations.

Trigger examples:

* Every 25 conversations
* Every 50 conversations
* Manual regeneration

The trigger mechanism should remain configurable.

---

# 6. Graph Execution Flow

```text
User Input
      │
      ▼
Conversation Loader
      │
      ▼
Memory Retrieval
      │
      ▼
Prompt Builder
      │
      ▼
LLM
      │
      ▼
Memory Extraction
      │
      ▼
Memory Storage
      │
      ▼
Reflection Check
      │
      ▼
Finish
```

Every conversation follows this sequence.

---

# 7. Error Handling Strategy

Each node should handle only the errors relevant to its responsibility.

Examples:

| Node              | Possible Failure             |
| ----------------- | ---------------------------- |
| Retrieve Memories | Qdrant unavailable           |
| Generate Response | Hugging Face timeout         |
| Persist Memories  | Database failure             |
| Reflection        | Reflection generation failed |

Whenever possible:

* Continue the conversation.
* Log the failure.
* Avoid breaking the user experience.

For example, if memory storage fails, the assistant should still return the generated response.

---

# 8. Future Nodes

The workflow should support additional nodes without restructuring the graph.

Potential nodes:

* Emotion Analysis
* Voice Transcription
* Image Understanding
* Calendar Lookup
* Reminder Generation
* Web Search
* Tool Calling
* Language Translation

New capabilities should be inserted into the workflow rather than replacing existing nodes.

---

# 9. Streaming Strategy

Responses should be streamed to the frontend.

Streaming should begin immediately after the language model starts generating tokens.

Memory extraction and persistence should occur only after the full response has been generated.

This keeps the application responsive while ensuring the memory system works with the complete conversation.

---

# 10. Architectural Principles

The LangGraph workflow follows these principles:

* One node, one responsibility.
* Shared immutable intent with mutable execution state.
* Keep nodes small and independently testable.
* Prefer adding new nodes over increasing node complexity.
* Avoid coupling nodes through direct function calls.
* Treat LangGraph as the single orchestration layer.

---

# 11. Guiding Principle

> **LangGraph is the conductor of the conversation. It doesn't generate intelligence itself—it coordinates memory, personality, context, and reasoning so that every response feels natural, consistent, and deeply personal.**
