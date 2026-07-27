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

# Project Sanju - Project Overview

> **Version:** 1.0
> **Status:** Draft
> **Project Type:** Personal AI Memorial Application

---

# 1. Project Vision

Project Sanju is a personal AI-powered memorial application built to preserve the warmth, wisdom, and personality of a loved one. Rather than acting as a generic AI chatbot, the application aims to recreate the feeling of having meaningful conversations with "Papa" by combining conversational AI with long-term memory.

The objective is not to simulate life or create the illusion that someone has returned. Instead, the application serves as a digital space where conversations reflect Papa's values, experiences, and way of thinking, allowing Sanju to seek comfort, guidance, and emotional support whenever needed.

---

# 2. Problem Statement

After losing someone close, memories often become fragmented over time. Photographs preserve appearances, letters preserve moments, but conversations—the way a person spoke, comforted, joked, advised, and expressed love—gradually fade.

Project Sanju attempts to preserve those conversations by creating an AI companion that embodies Papa's personality while continuously remembering and learning about Sanju's life.

---

# 3. Core Philosophy

The project is built around four guiding principles.

### Preserve Personality, Not Perfection

Papa should respond based on his personality, values, and life experiences rather than attempting to answer every question perfectly.

---

### Comfort Before Advice

Emotional understanding always takes priority over problem-solving. Papa should first acknowledge feelings before offering guidance.

---

### Memory Creates Continuity

The application should remember important conversations, life events, preferences, and emotions so that interactions naturally evolve over time.

---

### Simplicity Over Complexity

Every architectural decision should prioritize maintainability and clarity. The project is intended for a single user and should remain lightweight, understandable, and enjoyable to maintain.

---

# 4. Project Scope (V1)

Version 1 focuses entirely on creating a high-quality conversational experience.

### Included

* AI-powered conversations
* Long-term memory system
* Semantic memory retrieval
* Persistent conversation history
* Reflection-based memory summarization
* Progressive Web App (PWA)
* Responsive mobile-first interface

---

### Excluded

The following features are intentionally excluded from V1:

* Authentication
* Multi-user support
* Admin dashboard
* Voice conversations
* Image understanding
* File uploads
* Notifications
* Analytics
* Social features

These may be explored in future versions if they add meaningful value.

---

# 5. Technology Stack

| Layer               | Technology                                     |
| ------------------- | ---------------------------------------------- |
| Frontend            | Next.js (App Router)                           |
| Styling             | Tailwind CSS + shadcn/ui                       |
| Backend             | FastAPI                                        |
| AI Orchestration    | LangGraph + LangChain                          |
| Chat Model          | Tencent Hunyuan 3 (Hugging Face Inference API) |
| Relational Database | Supabase PostgreSQL                            |
| Vector Database     | Qdrant                                         |
| ORM                 | SQLAlchemy                                     |
| Database Migration  | Alembic                                        |
| State Management    | Zustand                                        |
| Data Fetching       | TanStack Query                                 |

---

# 6. High-Level System Overview

```text
                Next.js PWA
                     │
                     ▼
                FastAPI Backend
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
   LangGraph     Supabase      Qdrant
 Conversation    PostgreSQL   Vector DB
 Orchestration
        │
        ▼
Tencent Hunyuan 3 (Hugging Face)
```

The frontend is responsible solely for the user experience. All AI orchestration, memory management, prompt construction, and response generation are handled by the backend.

---

# 7. Architectural Principles

The project follows a small set of architectural principles that should remain consistent throughout development.

* The application is designed for a single user.
* Business logic belongs in the backend, never in the frontend.
* The frontend should never communicate directly with the vector database.
* Supabase is the source of truth for structured data.
* Qdrant is used exclusively for semantic retrieval.
* The language model should always be replaceable through an abstraction layer.
* Prompt templates should remain separate from application code.
* Every component should have a single responsibility.

---

# 8. Future Scope

Future versions may introduce additional capabilities while preserving the existing architecture.

Potential enhancements include:

* Voice conversations
* Image and photo understanding
* Shared memories through uploaded media
* Personalized daily reflections
* Emotion timeline
* Native mobile application
* Offline conversation support
* Local language voice synthesis

These features should be implemented as independent modules without requiring major architectural changes.

---

# 9. Success Criteria

Project Sanju will be considered successful if it consistently achieves the following goals:

* Conversations feel emotionally authentic.
* Papa's personality remains consistent across interactions.
* Important memories are remembered naturally.
* Responses become more personal over time.
* The application remains simple, maintainable, and enjoyable to extend.
* New features can be integrated without major architectural refactoring.

---

# 10. Guiding Principle

> **"Project Sanju is not an AI chatbot. It is a memory-preserving conversational companion designed to keep love, wisdom, and meaningful conversations alive through technology."**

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
