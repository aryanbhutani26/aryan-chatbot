import logging
import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession

from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService
from app.repositories.memory_repository import MemoryRepository
from app.database.models import Memory, MemoryStatus
from app.core.exceptions import VectorStoreUnavailableError

logger = logging.getLogger(__name__)


class MemoryRetriever:
    """Retrieves relevant long-term memories using semantic search."""

    def __init__(
        self,
        embed_service: EmbeddingService,
        qdrant_service: QdrantService,
        memory_repo: MemoryRepository,
    ):
        self._embed_service = embed_service
        self._qdrant_service = qdrant_service
        self._memory_repo = memory_repo

    async def retrieve(
        self,
        session: AsyncSession,
        query: str,
        top_k: int | None = None,
        score_threshold: float | None = None,
    ) -> list[Memory]:
        """
        Retrieve relevant memories for a given query string.

        Process:
        1. Embed the query string
        2. Semantic search in Qdrant to get memory IDs
        3. Fetch full memory records from PostgreSQL
        4. Filter to ACTIVE memories only
        5. Filter out expired memories
        6. Touch last_referenced_at for all retrieved memories
        7. Return the memories ranked by their Qdrant score
        """
        logger.debug(f"Retrieving memories for query: '{query}'")

        try:
            query_embedding = await self._embed_service.embed(query)
            qdrant_results = await self._qdrant_service.search_memories(
                query_embedding=query_embedding,
                top_k=top_k,
                score_threshold=score_threshold
            )
        except VectorStoreUnavailableError as exc:
            logger.warning(f"Vector store unavailable, skipping memory retrieval: {exc}")
            return []

        if not qdrant_results:
            logger.debug("No memories found above threshold.")
            return []

        # Extract UUIDs and create a mapping for ranking
        memory_ids = []
        scores = {}
        for res in qdrant_results:
            mem_id_str = res.get("memory_id")
            if mem_id_str:
                try:
                    mem_uuid = uuid.UUID(mem_id_str)
                    memory_ids.append(mem_uuid)
                    scores[mem_uuid] = res.get("score", 0.0)
                except ValueError:
                    logger.warning(f"Invalid UUID in Qdrant payload: {mem_id_str}")

        if not memory_ids:
            return []

        # Fetch full records from PostgreSQL
        memories = await self._memory_repo.get_by_ids(session, memory_ids)

        # Filter to ACTIVE memories only (exclude superseded/archived)
        active_memories = [m for m in memories if m.status == MemoryStatus.ACTIVE]

        # Filter out expired memories
        now = datetime.now(timezone.utc)
        active_memories = [
            m for m in active_memories
            if m.expires_at is None or m.expires_at > now
        ]

        # Sort memories to match Qdrant's ranking (descending score)
        active_memories.sort(key=lambda m: scores.get(m.id, 0.0), reverse=True)

        # Update last_referenced_at for active memories
        await self._memory_repo.update_last_referenced(
            session, [m.id for m in active_memories]
        )

        logger.debug(f"Retrieved {len(active_memories)} active memories from database.")
        return active_memories
