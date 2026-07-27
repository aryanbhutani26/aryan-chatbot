from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.api.dependencies.core import get_db, get_qdrant
from app.schemas.api import MemoryResponse, ErrorResponse
from app.repositories.memory_repository import MemoryRepository
from app.database.models import MemoryCategory
from app.memory.retriever import MemoryRetriever
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService
from app.core.exceptions import VectorStoreUnavailableError

router = APIRouter()

@router.get("/", response_model=list[MemoryResponse])
async def list_memories(
    category: Optional[str] = Query(None, description="Filter memories by category"),
    limit: int = 200,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """List long-term memories, optionally filtered by category."""
    repo = MemoryRepository()
    
    if category:
        try:
            mem_cat = MemoryCategory(category)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"error": {"code": "invalid_category", "message": f"Invalid category: {category}"}}
            )
        memories = await repo.get_by_category(db, mem_cat, limit=limit)
    else:
        memories = await repo.get_all(db, limit=limit, offset=offset)
        
    return [
        MemoryResponse(
            id=m.id,
            category=m.category.value,
            content=m.content,
            importance=m.importance,
            created_at=m.created_at,
            updated_at=m.updated_at,
            last_referenced_at=m.last_referenced_at
        ) for m in memories
    ]

@router.get("/search", response_model=list[MemoryResponse])
async def search_memories(
    q: str = Query(..., description="Query string for semantic search"),
    limit: int = 5,
    db: AsyncSession = Depends(get_db),
    qdrant: QdrantService = Depends(get_qdrant)
):
    """Search for relevant memories using semantic similarity."""
    if qdrant is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"error": {"code": "vector_store_unavailable", "message": "Vector store is not configured."}}
        )
        
    embed_service = EmbeddingService()
    repo = MemoryRepository()
    retriever = MemoryRetriever(embed_service, qdrant, repo)
    
    try:
        memories = await retriever.retrieve(db, query=q, top_k=limit)
    except VectorStoreUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"error": {"code": "vector_store_error", "message": str(exc)}}
        )
        
    return [
        MemoryResponse(
            id=m.id,
            category=m.category.value,
            content=m.content,
            importance=m.importance,
            created_at=m.created_at,
            updated_at=m.updated_at,
            last_referenced_at=m.last_referenced_at
        ) for m in memories
    ]
