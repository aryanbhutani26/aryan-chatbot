# Backend Architecture

> **Version:** 1.0
> **Status:** Draft

---

# 1. Purpose

The backend is responsible for the complete intelligence of Project Sanju. It orchestrates conversations, manages long-term memory, retrieves relevant context, interacts with the language model, and persists structured data.

The frontend should remain a presentation layer. Every AI-related operation, business rule, and data processing pipeline must reside within the backend.

---

# 2. Technology Stack

| Component           | Technology                                     |
| ------------------- | ---------------------------------------------- |
| Framework           | FastAPI                                        |
| AI Orchestration    | LangGraph                                      |
| LLM Framework       | LangChain                                      |
| Chat Model          | Tencent Hunyuan 3 (Hugging Face Inference API) |
| Relational Database | Supabase PostgreSQL                            |
| Vector Database     | Qdrant                                         |
| ORM                 | SQLAlchemy                                     |
| Database Migration  | Alembic                                        |
| Validation          | Pydantic v2                                    |
| Package Manager     | uv                                             |
| Configuration       | python-dotenv                                  |

---

# 3. Backend Responsibilities

The backend is responsible for:

* Managing conversations
* Retrieving relevant memories
* Constructing prompts
* Calling the language model
* Extracting new memories
* Storing structured memories
* Generating semantic embeddings
* Updating the vector database
* Maintaining conversation history
* Generating periodic reflections

The backend is **not** responsible for rendering UI or maintaining frontend state.

---

# 4. High-Level Request Flow

```text
User Message
      │
      ▼
 FastAPI Endpoint
      │
      ▼
 LangGraph Workflow
      │
      ├──────────────┐
      │              │
      ▼              ▼
 Memory         Conversation
 Retrieval        Context
      │              │
      └──────┬───────┘
             ▼
      Prompt Builder
             │
             ▼
 Tencent Hunyuan 3
             │
             ▼
 Response
             │
             ▼
 Memory Extraction
             │
      ┌──────┴────────┐
      ▼               ▼
 Supabase         Qdrant
```

Every conversation follows this same pipeline.

---

# 5. Project Structure

```text
backend/
│
├── app/
│   ├── api/
│   ├── graph/
│   ├── chat/
│   ├── memory/
│   ├── llm/
│   ├── prompts/
│   ├── vectorstore/
│   ├── repositories/
│   ├── database/
│   ├── schemas/
│   ├── core/
│   ├── utils/
│   └── main.py
│
├── tests/
├── pyproject.toml
└── .env
```

Each module owns a single responsibility.

---

# 6. Module Responsibilities

## API

Provides REST endpoints and request validation.

Responsibilities:

* Receive requests
* Validate input
* Return responses

Business logic must never exist inside API routes.

---

## Graph

Contains the LangGraph workflow.

Responsibilities:

* Define graph state
* Register nodes
* Control execution flow

The graph acts as the application's orchestration engine.

---

## Chat

Responsible for generating AI responses.

Responsibilities:

* Assemble prompts
* Inject memory
* Call the LLM
* Format responses

---

## Memory

Responsible for long-term memory management.

Responsibilities:

* Extract memories
* Score importance
* Retrieve memories
* Generate reflections
* Update existing memories

---

## LLM

Acts as an abstraction layer over language models.

Current implementation:

* Tencent Hunyuan 3

Future implementations should be interchangeable without modifying business logic.

---

## Vector Store

Handles all interactions with Qdrant.

Responsibilities:

* Generate embeddings
* Store vectors
* Perform similarity search

No business logic belongs here.

---

## Repositories

Responsible only for database operations.

Repositories should never contain AI logic.

---

## Database

Contains:

* SQLAlchemy models
* Database session
* Alembic migrations
* Database configuration

---

## Prompts

Stores all prompt templates as Markdown files.

Examples:

* System Prompt
* Memory Prompt
* Reflection Prompt
* Conversation Prompt

Prompt templates must never be hardcoded into Python files.

---

# 7. Architectural Principles

The backend follows these core principles.

## Separation of Concerns

Every module has exactly one responsibility.

---

## Dependency Inversion

High-level services should depend on interfaces rather than concrete implementations.

This allows replacing the language model without affecting the application.

---

## Replaceable Components

The following components should always remain interchangeable:

* LLM
* Embedding Model
* Vector Database

Changing one should not require changes elsewhere in the application.

---

## Asynchronous First

All external operations should be asynchronous.

Examples:

* Database queries
* API requests
* Vector search
* LLM inference

---

## Configuration Driven

All secrets and configurable values must come from environment variables.

No API keys or URLs should be hardcoded.

---

# 8. Error Handling

The backend should fail gracefully.

Expected failures include:

* LLM timeout
* Hugging Face API unavailable
* Database unavailable
* Empty vector search
* Invalid user request

Errors should produce meaningful responses while logging sufficient debugging information.

---

# 9. Logging

Every request should be traceable.

Important events include:

* Incoming request
* LLM invocation
* Memory retrieval
* Memory creation
* Reflection generation
* Database failures
* Vector search failures

Sensitive conversation content should never be exposed in logs.

---

# 10. Coding Standards

The backend should follow these conventions:

* Follow SOLID principles.
* Keep functions focused on a single responsibility.
* Prefer composition over inheritance.
* Avoid duplicate business logic.
* Use type hints throughout the project.
* Write self-documenting code.
* Keep modules loosely coupled.
* Write reusable services instead of utility-heavy code.

---

# 11. Future Extensibility

The architecture should support future capabilities without major restructuring.

Potential additions include:

* Voice conversations
* Image understanding
* Local LLM support
* Multiple chat models
* Hybrid retrieval
* Tool calling
* Emotion detection
* Scheduled reflections

Each feature should be implemented as an independent module rather than modifying existing components.

---

# 12. Guiding Principle

> **The backend is the brain of Project Sanju. It should remain modular, replaceable, and easy to reason about, allowing the conversational experience to evolve without compromising maintainability or architectural clarity.**
