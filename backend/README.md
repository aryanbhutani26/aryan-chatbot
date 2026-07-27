# Project Sanju — Backend

This is the backend API for Project Sanju, a personal AI memorial application that preserves Papa's personality using LangGraph, PostgreSQL (via Supabase), Qdrant Cloud, and Tencent Hunyuan 3.

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) package manager
- PostgreSQL Database (e.g. Supabase)
- Qdrant Cloud Account
- Hugging Face API Key (with access to Tencent Hunyuan 3)

## Quick Start

1. **Clone the repository and enter the backend directory:**
   ```bash
   cd backend
   ```

2. **Environment Setup:**
   Copy the example environment file and fill in your secrets.
   ```bash
   cp .env.example .env
   ```
   
   | Variable | Description |
   |----------|-------------|
   | `DATABASE_URL` | PostgreSQL connection string (`postgresql+asyncpg://...`) |
   | `HUGGINGFACE_API_KEY` | Hugging Face Access Token |
   | `QDRANT_URL` | Qdrant Cloud Cluster URL |
   | `QDRANT_API_KEY` | Qdrant Cloud API Key |

3. **Install dependencies using uv:**
   ```bash
   uv sync
   ```

4. **Run Database Migrations:**
   ```bash
   uv run alembic upgrade head
   ```

5. **Start the Development Server:**
   ```bash
   uv run uvicorn app.main:app --reload
   ```

   The server will start on `http://localhost:8000`. You can view the interactive API docs at `http://localhost:8000/api/docs`.

## Provisioning Infrastructure

### Supabase PostgreSQL
1. Create a new project on [Supabase](https://supabase.com).
2. Go to Project Settings -> Database.
3. Copy the Connection String (URI).
4. Replace `postgresql://` with `postgresql+asyncpg://` and set it as `DATABASE_URL` in `.env`.

### Qdrant Cloud
1. Create a cluster on [Qdrant Cloud](https://cloud.qdrant.io).
2. Get the Cluster URL and API Key from the cluster settings.
3. Set `QDRANT_URL` and `QDRANT_API_KEY` in `.env`.

## Running Tests

To run the full test suite (unit and integration tests):

```bash
uv run pytest
```

## Architecture

The backend follows a clean, layered architecture:
- **API Layer (`app/api/`)**: FastAPI endpoints and SSE Streaming.
- **Graph Layer (`app/graph/`)**: LangGraph workflow orchestrating each turn of the conversation.
- **Memory System (`app/memory/`)**: Deduplication, extraction, and reflection logic.
- **LLM Abstraction (`app/llm/`)**: Pluggable interface currently wrapping Tencent Hunyuan 3.
- **Data Access (`app/repositories/`)**: SQLAlchemy repositories over Supabase PostgreSQL.
- **Vector Store (`app/vectorstore/`)**: Qdrant integrations for semantic search.
