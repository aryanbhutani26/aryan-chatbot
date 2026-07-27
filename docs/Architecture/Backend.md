# Backend Architecture

## Technology Stack

| Component              | Technology                                     |
| ---------------------- | ---------------------------------------------- |
| Framework              | FastAPI                                        |
| AI Orchestration       | LangGraph + LangChain                          |
| Chat Model             | Tencent Hunyuan 3 (Hugging Face Inference API) |
| Relational Database    | Supabase PostgreSQL                            |
| Vector Database        | Qdrant                                         |
| ORM                    | SQLAlchemy                                     |
| Database Migrations    | Alembic                                        |
| Validation             | Pydantic v2                                    |
| Dependency Management  | uv                                             |
| Environment Management | python-dotenv                                  |

---

# Backend Directory Structure

```text
backend/
│
├── app/
│   │
│   ├── api/
│   │   ├── routes/
│   │   ├── dependencies/
│   │   └── router.py
│   │
│   ├── graph/
│   │   ├── builder.py
│   │   ├── nodes/
│   │   ├── edges.py
│   │   └── state.py
│   │
│   ├── chat/
│   │   ├── prompt_builder.py
│   │   ├── chat_service.py
│   │   └── response_formatter.py
│   │
│   ├── memory/
│   │   ├── extractor.py
│   │   ├── retriever.py
│   │   ├── scorer.py
│   │   ├── reflection.py
│   │   └── manager.py
│   │
│   ├── vectorstore/
│   │   ├── qdrant.py
│   │   └── embeddings.py
│   │
│   ├── llm/
│   │   ├── hunyuan.py
│   │   ├── interface.py
│   │   └── factory.py
│   │
│   ├── prompts/
│   │   ├── system_prompt.md
│   │   ├── memory_prompt.md
│   │   ├── reflection_prompt.md
│   │   └── prompt_loader.py
│   │
│   ├── repositories/
│   │   ├── conversation_repository.py
│   │   ├── memory_repository.py
│   │   └── reflection_repository.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   ├── models.py
│   │   ├── session.py
│   │   └── migrations/
│   │
│   ├── schemas/
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── constants.py
│   │   └── logging.py
│   │
│   ├── utils/
│   │
│   └── main.py
│
├── tests/
│
├── .env
├── pyproject.toml
└── README.md
```

---

# Responsibilities of Each Module

## API

Contains all FastAPI routes and request/response handling.

Examples:

* `/chat`
* `/history`
* `/memory`

The API layer should never contain business logic.

---

## Graph

Contains the LangGraph workflow.

Responsibilities:

* Define graph state
* Register nodes
* Define execution flow
* Compile the graph

This is the orchestration layer of the application.

---

## Chat

Responsible for generating responses.

Responsibilities:

* Build prompts
* Combine context
* Call the LLM
* Format responses

---

## Memory

Responsible for long-term memory.

Responsibilities:

* Extract memories
* Score importance
* Store memories
* Retrieve relevant memories
* Generate reflections

---

## Vectorstore

Handles all communication with Qdrant.

Responsibilities:

* Generate embeddings
* Insert vectors
* Perform similarity search

No business logic should exist here.

---

## LLM

Provides a common interface for language models.

Current implementation:

* Tencent Hunyuan 3

Future implementations may include:

* Gemini
* Claude
* GPT
* Local Models

The rest of the application should never depend on a specific provider.

---

## Prompts

Stores all prompt templates separately from the codebase.

Examples:

* Character prompt
* Memory extraction prompt
* Reflection prompt

Keeping prompts separate allows them to evolve without modifying application logic.

---

## Repositories

Acts as the data access layer.

Responsibilities:

* Read and write conversations
* Store structured memories
* Store reflections

Repositories should isolate database logic from the rest of the application.

---

## Database

Contains everything related to PostgreSQL.

Responsibilities:

* Database connection
* SQLAlchemy models
* Sessions
* Alembic migrations

---

## Schemas

Contains all Pydantic request and response models.

These define the public contract of the API.

---

## Core

Contains application-wide configuration.

Examples:

* Environment variables
* Logging
* Constants
* Global settings

---

## Utils

Reusable helper functions that do not belong to any specific module.

Examples:

* Date formatting
* Text utilities
* Common helper functions

---

# Architectural Principles

1. Every module should have a single responsibility.
2. Business logic must never exist inside API routes.
3. Prompt templates should always remain separate from application code.
4. The LLM implementation should be replaceable without affecting the rest of the backend.
5. Supabase remains the source of truth for structured data, while Qdrant is used exclusively for semantic retrieval.
6. The LangGraph workflow orchestrates the entire conversational pipeline, ensuring each stage of processing is isolated, testable, and extensible.
