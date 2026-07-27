import uuid
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession
from langgraph.graph.state import CompiledStateGraph

from app.database.session import get_db
from app.llm.interface import BaseLLM
from app.llm.factory import LLMFactory
from app.vectorstore.qdrant import QdrantService, create_qdrant_client
from app.graph.builder import build_graph

# We will reuse the same client across requests
_qdrant_client = None

def get_qdrant() -> QdrantService | None:
    """Dependency that provides the Qdrant service."""
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = create_qdrant_client()
        
    if _qdrant_client:
        return QdrantService(_qdrant_client)
    return None

def get_llm() -> BaseLLM:
    """Dependency that provides an LLM instance."""
    return LLMFactory.create()

def get_graph() -> CompiledStateGraph:
    """Dependency that provides the compiled LangGraph workflow."""
    return build_graph()
