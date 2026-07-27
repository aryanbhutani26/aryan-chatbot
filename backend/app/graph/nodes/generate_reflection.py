import logging
from app.graph.state import ConversationState
from app.database.session import get_session_factory
from app.llm.factory import LLMFactory
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService, create_qdrant_client
from app.repositories.memory_repository import MemoryRepository
from app.repositories.reflection_repository import ReflectionRepository
from app.repositories.conversation_repository import ConversationRepository
from app.memory.reflection import ReflectionService

logger = logging.getLogger(__name__)

async def generate_reflection(state: ConversationState) -> dict:
    """
    Calls ReflectionService to conditionally generate a reflection summary.
    """
    client = create_qdrant_client()
    if client is None:
        logger.warning("Vector store is not configured. Cannot generate reflection.")
        return {}

    llm = LLMFactory.create()
    embed_service = EmbeddingService()
    qdrant_service = QdrantService(client)
    memory_repo = MemoryRepository()
    reflection_repo = ReflectionRepository()
    conversation_repo = ConversationRepository()
    
    reflection_service = ReflectionService(
        llm=llm,
        embed_service=embed_service,
        qdrant_service=qdrant_service,
        memory_repo=memory_repo,
        reflection_repo=reflection_repo,
        conversation_repo=conversation_repo
    )
    
    try:
        async with get_session_factory()() as session:
            await reflection_service.maybe_generate_reflection(session)
            await session.commit()
    except Exception as exc:
        logger.error(f"Failed during reflection generation, suppressing error: {exc}")
    finally:
        await client.close()
        
    return {}
