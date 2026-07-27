import logging
from app.graph.state import ConversationState
from app.database.session import get_session_factory
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService, create_qdrant_client
from app.repositories.memory_repository import MemoryRepository
from app.memory.retriever import MemoryRetriever
from app.core.exceptions import VectorStoreUnavailableError
from app.core.config import get_settings

logger = logging.getLogger(__name__)

async def retrieve_memories(state: ConversationState) -> dict:
    """
    Retrieves relevant memories based on the user's message.
    """
    user_message = state.get("user_message")
    if not user_message:
        return {"retrieved_memories": []}

    settings = get_settings()
    
    # We should fetch dependencies
    embed_service = EmbeddingService()
    client = create_qdrant_client()
    
    if client is None:
        logger.warning("Vector store is not configured. Continuing with empty memories.")
        return {"retrieved_memories": []}
        
    qdrant_service = QdrantService(client)
    memory_repo = MemoryRepository()
    
    retriever = MemoryRetriever(
        embed_service=embed_service,
        qdrant_service=qdrant_service,
        memory_repo=memory_repo
    )
    
    try:
        async with get_session_factory()() as session:
            memories = await retriever.retrieve(
                session=session,
                query=user_message,
                top_k=settings.memory_retrieval_top_k,
                score_threshold=settings.memory_retrieval_score_threshold
            )
            # Memory objects might be bound to the session, we should expunge them or return dicts?
            # State uses list[Memory], which is fine if we don't access lazy-loaded relationships.
            # But they are loaded. We can just return them.
            return {"retrieved_memories": memories}
    except VectorStoreUnavailableError as exc:
        logger.warning(f"Vector store unavailable: {exc}. Continuing with empty memories.")
        return {"retrieved_memories": []}
    finally:
        await client.close()
