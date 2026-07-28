import logging
from app.graph.state import ConversationState
from app.database.session import get_session_factory
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService, create_qdrant_client
from app.repositories.memory_repository import MemoryRepository
from app.repositories.timeline_repository import TimelineRepository
from app.memory.manager import MemoryManager
import uuid

logger = logging.getLogger(__name__)


async def persist_memories(state: ConversationState) -> dict:
    """
    Persists new extracted memories and timeline events.
    Failures here are logged but do not propagate.
    """
    new_memories = state.get("new_memories", [])
    new_timeline_events = state.get("new_timeline_events", [])
    conversation_id = state.get("conversation_id")

    if not new_memories and not new_timeline_events:
        return {}

    client = create_qdrant_client()
    if client is None:
        logger.warning("Vector store is not configured. Cannot persist memories.")
        return {}

    embed_service = EmbeddingService()
    qdrant_service = QdrantService(client)
    memory_repo = MemoryRepository()
    timeline_repo = TimelineRepository()

    manager = MemoryManager(
        embed_service=embed_service,
        qdrant_service=qdrant_service,
        memory_repo=memory_repo,
    )

    try:
        async with get_session_factory()() as session:
            # Persist memories
            if new_memories:
                await manager.persist_memories(session, new_memories)

            # Persist timeline events
            for event in new_timeline_events:
                if not event.get("title") or not event.get("event_type"):
                    continue
                try:
                    await timeline_repo.create(
                        session,
                        conversation_id=uuid.UUID(conversation_id) if conversation_id else None,
                        event_type=str(event["event_type"]),
                        title=str(event["title"]),
                        description=str(event.get("description", "")),
                        person_involved=event.get("person_involved"),
                        event_date=event.get("event_date"),
                        importance=int(event.get("importance", 5)),
                        emotion=event.get("emotion"),
                    )
                except Exception as exc:
                    logger.warning(f"Failed to persist timeline event: {exc}")

            # Archive expired memories
            archived_count = await manager.archive_expired(session)
            if archived_count:
                logger.info(f"Archived {archived_count} expired memories.")

            await session.commit()
    except Exception as exc:
        logger.error(f"Failed to persist memories, suppressing error: {exc}")
    finally:
        await client.close()

    return {}
