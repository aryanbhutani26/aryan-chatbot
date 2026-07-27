from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.api.dependencies.core import get_db, get_llm, get_qdrant
from app.schemas.api import HealthResponse
from app.vectorstore.qdrant import QdrantService
from app.llm.interface import BaseLLM

router = APIRouter(tags=["health"])

@router.get("/health", response_model=HealthResponse)
async def health_check(
    db: AsyncSession = Depends(get_db),
    llm: BaseLLM = Depends(get_llm),
    qdrant: QdrantService | None = Depends(get_qdrant)
):
    """
    Enhanced health check returning status of critical downstream services.
    """
    status_db = False
    status_vector = False
    status_llm = False
    
    # 1. Check DB
    try:
        result = await db.execute(text("SELECT 1"))
        if result.scalar() == 1:
            status_db = True
    except Exception:
        pass

    # 2. Check Qdrant
    if qdrant is not None:
        try:
            collections = await qdrant._client.get_collections()
            status_vector = True
        except Exception:
            pass

    # 3. Check LLM
    if llm is not None:
        status_llm = True

    overall_status = "healthy" if (status_db and status_vector and status_llm) else "degraded"
    
    return HealthResponse(
        status=overall_status,
        database=status_db,
        vectorstore=status_vector,
        llm=status_llm
    )
