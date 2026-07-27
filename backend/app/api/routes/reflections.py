from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.core import get_db, get_llm, get_qdrant
from app.schemas.api import ReflectionResponse, ErrorResponse
from app.repositories.reflection_repository import ReflectionRepository
from app.repositories.memory_repository import MemoryRepository
from app.repositories.conversation_repository import ConversationRepository
from app.memory.reflection import ReflectionService
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService
from app.llm.interface import BaseLLM

router = APIRouter()

@router.get("/", response_model=list[ReflectionResponse])
async def list_reflections(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """List all generated reflections."""
    repo = ReflectionRepository()
    reflections = await repo.get_all(db, limit=limit, offset=offset)
    
    return [
        ReflectionResponse(
            id=r.id,
            summary=r.summary,
            generated_at=r.generated_at
        ) for r in reflections
    ]

@router.post("/generate", status_code=status.HTTP_202_ACCEPTED)
async def trigger_reflection(
    db: AsyncSession = Depends(get_db),
    llm: BaseLLM = Depends(get_llm),
    qdrant: QdrantService = Depends(get_qdrant)
):
    """
    Manually trigger generation of a new reflection.
    Usually happens automatically based on REFLECTION_THRESHOLD.
    """
    if qdrant is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"error": {"code": "vector_store_unavailable", "message": "Vector store is not configured."}}
        )

    embed_service = EmbeddingService()
    memory_repo = MemoryRepository()
    reflection_repo = ReflectionRepository()
    conversation_repo = ConversationRepository()
    
    service = ReflectionService(
        llm=llm,
        embed_service=embed_service,
        qdrant_service=qdrant,
        memory_repo=memory_repo,
        reflection_repo=reflection_repo,
        conversation_repo=conversation_repo
    )
    
    try:
        await service.generate_reflection(db)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": {"code": "reflection_failed", "message": str(exc)}}
        )
        
    return {"status": "Reflection triggered successfully."}
