# API Design

> **Version:** 1.0
> **Status:** Draft

---

# 1. Purpose

The API serves as the communication layer between the Next.js frontend and the FastAPI backend.

The frontend should never interact directly with:

* LangGraph
* Qdrant
* Supabase
* Hugging Face APIs

All interactions must go through the backend.

---

# 2. Design Principles

The API follows these principles:

* Resource-oriented endpoints
* RESTful conventions
* JSON request/response format
* Server-Sent Events (SSE) for streaming AI responses
* Stateless requests
* Consistent error responses
* Version-ready (`/api/v1`)

---

# 3. Base URL

```text
/api/v1
```

---

# 4. Endpoints

## Chat

### Send Message

```http
POST /chat
```

Starts or continues a conversation.

### Request

```json
{
  "conversation_id": "uuid | null",
  "message": "How are you today?"
}
```

If `conversation_id` is `null`, a new conversation is created.

---

### Response (Non-streaming)

```json
{
  "conversation_id": "uuid",
  "assistant_message": "...",
  "created_at": "..."
}
```

---

### Response (Streaming)

The preferred mode for chat responses.

Uses **Server-Sent Events (SSE)** to stream tokens as they are generated.

---

## Conversations

### List Conversations

```http
GET /conversations
```

Returns all conversations ordered by most recent activity.

---

### Get Conversation

```http
GET /conversations/{conversation_id}
```

Returns:

* Conversation metadata
* Complete message history

---

### Delete Conversation

```http
DELETE /conversations/{conversation_id}
```

Deletes a conversation and all associated messages.

Associated memories remain unless explicitly removed.

---

## Memories

### List Memories

```http
GET /memories
```

Returns stored long-term memories.

Supports optional filters:

* Category
* Importance
* Date

---

### Search Memories

```http
GET /memories/search?q=...
```

Performs semantic search using Qdrant.

---

## Reflections

### List Reflections

```http
GET /reflections
```

Returns all generated reflection summaries.

---

### Generate Reflection

```http
POST /reflections/generate
```

Triggers manual reflection generation.

Primarily intended for development and testing.

---

## Health

### Health Check

```http
GET /health
```

Returns service status.

Example:

```json
{
  "status": "healthy",
  "database": true,
  "vectorstore": true,
  "llm": true
}
```

Useful for deployment monitoring.

---

# 5. Error Format

All errors should follow a consistent structure.

```json
{
  "error": {
    "code": "MEMORY_NOT_FOUND",
    "message": "Memory could not be found."
  }
}
```

This format should be used across the entire API.

---

# 6. Status Codes

| Code | Meaning                      |
| ---- | ---------------------------- |
| 200  | Success                      |
| 201  | Resource Created             |
| 204  | Resource Deleted             |
| 400  | Invalid Request              |
| 404  | Resource Not Found           |
| 422  | Validation Error             |
| 500  | Internal Server Error        |
| 503  | External Service Unavailable |

---

# 7. Streaming

AI responses should stream using Server-Sent Events.

Advantages:

* Faster perceived response time
* Better conversational experience
* Lower latency perception
* Simpler than WebSockets for one-way streaming

The frontend should render tokens as they arrive.

Memory extraction and persistence occur only after streaming completes.

---

# 8. API Principles

* Keep endpoints focused.
* Never expose internal LangGraph state.
* Never expose prompt templates.
* Never expose vector embeddings.
* Return only information required by the frontend.
* Maintain backward compatibility for future API versions.

---

# 9. Guiding Principle

> **The API should present a clean, stable, and technology-agnostic interface. The frontend communicates with resources, not implementation details.**

# Implementation Roadmap

> **Version:** 1.0
> **Status:** Draft

---

# Objective

This roadmap defines the recommended implementation order for Project Sanju's backend.

Each phase builds upon the previous one. Claude should complete one phase, verify its correctness, and only then proceed to the next phase.

The goal is to produce a production-quality backend incrementally rather than generating the entire project in a single pass.

---

# Phase 1 — Project Initialization

## Objective

Create the project foundation.

### Deliverables

* Initialize FastAPI project
* Configure `uv`
* Configure project dependencies
* Create backend folder structure
* Configure `.env` loading
* Configure logging
* Create `/health` endpoint

### Definition of Done

* Application starts successfully
* Health endpoint returns `200 OK`
* Folder structure matches documentation
* Environment variables load correctly

---

# Phase 2 — Database Layer

## Objective

Establish PostgreSQL connectivity.

### Deliverables

* SQLAlchemy setup
* Database session management
* Base models
* Alembic configuration
* Initial migrations
* Database configuration module

### Definition of Done

* Database connection succeeds
* Tables created through migrations
* Sessions work correctly
* CRUD operations verified

---

# Phase 3 — Repository Layer

## Objective

Separate persistence logic from business logic.

### Deliverables

Repositories for:

* Conversations
* Messages
* Memories
* Reflections

### Definition of Done

* No SQL exists outside repositories
* CRUD operations fully tested

---

# Phase 4 — LLM Layer

## Objective

Create a provider-independent LLM abstraction.

### Deliverables

* LLM interface
* Tencent Hunyuan implementation
* Factory pattern
* Configuration handling

### Definition of Done

* Backend can successfully generate a response
* Switching providers requires minimal code changes

---

# Phase 5 — Prompt Management

## Objective

Centralize prompt templates.

### Deliverables

* Prompt loader
* System prompt
* Memory prompt
* Reflection prompt
* Prompt versioning

### Definition of Done

* No prompts hardcoded in Python
* Prompts load dynamically

---

# Phase 6 — Vector Store

## Objective

Integrate Qdrant.

### Deliverables

* Qdrant client
* Collection creation
* Embedding generation
* Similarity search

### Definition of Done

* Memories successfully indexed
* Semantic search returns relevant results

---

# Phase 7 — Memory System

## Objective

Implement long-term memory.

### Deliverables

* Memory extraction
* Memory scoring
* Memory update logic
* Duplicate detection
* Reflection generation

### Definition of Done

* Important information becomes memories
* Duplicate memories are avoided
* Existing memories can be updated

---

# Phase 8 — LangGraph Workflow

## Objective

Implement the orchestration layer.

### Deliverables

Nodes for:

* Load Conversation
* Retrieve Memories
* Memory Context Builder
* Build Prompt
* Generate Response
* Extract Memories
* Persist Memories
* Reflection Check

### Definition of Done

* Complete graph executes successfully
* Nodes remain independently testable
* Shared state flows correctly

---

# Phase 9 — Chat API

## Objective

Expose the conversational workflow through FastAPI.

### Deliverables

Endpoints:

* POST /chat
* GET /conversations
* GET /conversations/{id}
* DELETE /conversations/{id}
* GET /memories
* GET /reflections

### Definition of Done

* Frontend can communicate exclusively through the API
* Request validation implemented
* Error handling standardized

---

# Phase 10 — Streaming

## Objective

Provide real-time responses.

### Deliverables

* Server-Sent Events (SSE)
* Token streaming
* Graceful cancellation
* Stream completion handling

### Definition of Done

* Responses stream incrementally
* Memory processing begins only after streaming completes

---

# Phase 11 — Testing

## Objective

Verify correctness and reliability.

### Deliverables

* Unit tests
* Integration tests
* LangGraph workflow tests
* Repository tests
* API endpoint tests

### Definition of Done

* Core modules covered by automated tests
* Major workflows execute successfully

---

# Phase 12 — Production Readiness

## Objective

Prepare the backend for deployment.

### Deliverables

* Docker support
* Environment validation
* Health checks
* Structured logging
* Configuration validation
* Performance optimizations

### Definition of Done

* Backend deploys successfully
* Startup validation passes
* Logs provide sufficient operational insight

---

# Engineering Guidelines

Throughout every phase, the following principles must be followed:

* Complete one phase before starting the next.
* Do not bypass abstractions for convenience.
* Keep business logic independent of frameworks.
* Prefer readability over clever implementations.
* Use asynchronous operations where appropriate.
* Write modular, reusable, and testable code.
* Keep functions focused on a single responsibility.
* Avoid premature optimization.

---

# Final Deliverable

By the completion of all phases, the backend should provide:

* A modular FastAPI application.
* A fully orchestrated LangGraph workflow.
* Long-term memory backed by PostgreSQL and Qdrant.
* Streaming AI conversations.
* Clean architectural boundaries.
* Replaceable AI providers.
* A maintainable and extensible codebase.

---

# Guiding Principle

> **Build the backend one stable layer at a time. A well-structured foundation is more valuable than rapidly generating features that are difficult to maintain.**
