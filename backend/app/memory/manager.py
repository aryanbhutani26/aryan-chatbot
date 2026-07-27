import logging
import uuid
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService
from app.repositories.memory_repository import MemoryRepository
from app.database.models import MemoryCategory
from app.core.exceptions import VectorStoreUnavailableError

logger = logging.getLogger(__name__)

class MemoryManager:
    """Orchestrates memory persistence and deduplication."""

    def __init__(
        self,
        embed_service: EmbeddingService,
        qdrant_service: QdrantService,
        memory_repo: MemoryRepository,
    ):
        self._embed_service = embed_service
        self._qdrant_service = qdrant_service
        self._memory_repo = memory_repo

    async def persist_memories(
        self,
        session: AsyncSession,
        extracted_memories: list[dict[str, Any]]
    ) -> None:
        """
        Persist extracted memories with semantic deduplication.
        
        For each memory:
        1. Embed the new content.
        2. Search Qdrant for very similar existing memories (score > 0.85).
        3. If duplicate found, update existing PostgreSQL record and Qdrant payload/vector.
        4. If no duplicate, create new PostgreSQL record, upsert vector to Qdrant,
           and link embedding_id.
        """
        if not extracted_memories:
            return
            
        logger.info(f"Persisting {len(extracted_memories)} memories...")
        
        # We need collections to exist in Qdrant
        try:
            await self._qdrant_service.ensure_collections()
        except VectorStoreUnavailableError as exc:
            logger.error(f"Cannot persist memories, vector store unavailable: {exc}")
            return
            
        for mem_data in extracted_memories:
            category_str = mem_data.get("category")
            content = mem_data.get("content")
            importance = mem_data.get("importance", 1)
            
            if not category_str or not content:
                continue
                
            try:
                category = MemoryCategory(category_str)
            except ValueError:
                logger.warning(f"Unknown memory category: {category_str}, defaulting to Reflection")
                category = MemoryCategory.REFLECTION
                
            # 1. Embed the content
            embedding = await self._embed_service.embed(content)
            
            # 2. Check for duplicates (semantic similarity > 0.85)
            duplicate_id = None
            try:
                results = await self._qdrant_service.search_memories(
                    query_embedding=embedding,
                    top_k=1,
                    score_threshold=0.85
                )
                if results:
                    duplicate_id = uuid.UUID(results[0]["memory_id"])
            except Exception as exc:
                logger.warning(f"Failed to check duplicates in Qdrant: {exc}")
                
            if duplicate_id:
                # 3. Update existing
                logger.debug(f"Duplicate found {duplicate_id}, updating existing memory.")
                
                # Fetch existing to merge importance if needed, but for now we just overwrite
                await self._memory_repo.update(
                    session,
                    duplicate_id,
                    content=content,
                    importance=importance
                )
                
                # Update Qdrant
                payload = {
                    "category": category.value,
                    "importance": importance,
                    "content": content
                }
                try:
                    await self._qdrant_service.upsert_memory(duplicate_id, embedding, payload)
                except Exception as exc:
                    logger.error(f"Failed to update memory in Qdrant: {exc}")
            else:
                # 4. Insert new
                logger.debug(f"No duplicate found, creating new memory.")
                
                # We need a new UUID for the vector. We'll create the DB record first without embedding_id.
                new_memory = await self._memory_repo.create(
                    session,
                    category=category,
                    content=content,
                    importance=importance
                )
                
                payload = {
                    "category": category.value,
                    "importance": importance,
                    "content": content
                }
                
                try:
                    await self._qdrant_service.upsert_memory(new_memory.id, embedding, payload)
                    # Link embedding_id (which is the same as memory.id in our design)
                    await self._memory_repo.update(
                        session,
                        new_memory.id,
                        embedding_id=new_memory.id
                    )
                except Exception as exc:
                    logger.error(f"Failed to insert memory into Qdrant: {exc}")
                    # We could rollback or just leave the DB record without embedding_id
                    
        logger.info("Finished persisting memories.")
