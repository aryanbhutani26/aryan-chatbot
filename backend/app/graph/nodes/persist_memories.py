import logging
from app.graph.state import ConversationState
from app.database.session import get_session_factory
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService, create_qdrant_client
from app.repositories.memory_repository import MemoryRepository
from app.memory.manager import MemoryManager

logger = logging.getLogger(__name__)

async def persist_memories(state: ConversationState) -> dict:
    """
    Persists new extracted memories using MemoryManager.
    Failures here are logged but do not propagate.
    """
    new_memories = state.get("new_memories", [])
    if not new_memories:
        return {}
        
    client = create_qdrant_client()
    if client is None:
        logger.warning("Vector store is not configured. Cannot persist memories.")
        return {}

    embed_service = EmbeddingService()
    qdrant_service = QdrantService(client)
    memory_repo = MemoryRepository()
    
    manager = MemoryManager(
        embed_service=embed_service,
        qdrant_service=qdrant_service,
        memory_repo=memory_repo
    )
    
    try:
        async with get_session_factory()() as session:
            await manager.persist_memories(session, new_memories)
            # Need to commit because MemoryManager creates/updates records but doesn't commit natively
            # The async_sessionmaker is autocommit=False.
            # Usually get_db() dependency commits, but here we manually manage the session.
            await session.commit()
    except Exception as exc:
        logger.error(f"Failed to persist memories, suppressing error: {exc}")
    finally:
        await client.close()
        
    return {}
