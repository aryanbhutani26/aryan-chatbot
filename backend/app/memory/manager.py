import logging
import uuid
from datetime import datetime, timezone, timedelta
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService
from app.repositories.memory_repository import MemoryRepository
from app.database.models import MemoryCategory, MemoryStatus
from app.core.exceptions import VectorStoreUnavailableError
from app.core.config import get_settings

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
        self._settings = get_settings()

    async def persist_memories(
        self,
        session: AsyncSession,
        extracted_memories: list[dict[str, Any]],
    ) -> None:
        """
        Persist extracted memories with semantic deduplication.

        For each memory:
        1. Embed the new content.
        2. Search Qdrant for very similar existing memories (score > 0.85).
        3. If duplicate found: supersede the old memory, create new one.
        4. If no duplicate, create new PostgreSQL record, upsert vector to Qdrant,
           and link embedding_id.
        5. Set expires_at based on importance using configured decay formula.
        """
        if not extracted_memories:
            return

        logger.info(f"Persisting {len(extracted_memories)} memories...")

        try:
            await self._qdrant_service.ensure_collections()
        except VectorStoreUnavailableError as exc:
            logger.error(f"Cannot persist memories, vector store unavailable: {exc}")
            return

        for mem_data in extracted_memories:
            category_str = mem_data.get("category")
            content = mem_data.get("content")
            importance = mem_data.get("importance", 1)
            emotion = mem_data.get("emotion")
            confidence = mem_data.get("confidence", 0.8)

            if not category_str or not content:
                continue

            try:
                category = MemoryCategory(category_str)
            except ValueError:
                logger.warning(f"Unknown memory category: {category_str}, defaulting to Reflection")
                category = MemoryCategory.REFLECTION

            embedding = await self._embed_service.embed(content)

            # Check for duplicates (semantic similarity > 0.85)
            duplicate_id = None
            try:
                results = await self._qdrant_service.search_memories(
                    query_embedding=embedding,
                    top_k=1,
                    score_threshold=0.85,
                )
                if results:
                    duplicate_id = uuid.UUID(results[0]["memory_id"])
            except Exception as exc:
                logger.warning(f"Failed to check duplicates in Qdrant: {exc}")

            if duplicate_id:
                # Supersede the old memory
                logger.debug(f"Duplicate found {duplicate_id}, superseding old memory.")
                await self._memory_repo.update_status(
                    session,
                    duplicate_id,
                    status=MemoryStatus.SUPERSEDED,
                )

            # Create new memory with emotion, confidence, and expiry
            expires_at = self._compute_expiry(importance)

            new_memory = await self._memory_repo.create(
                session,
                category=category,
                content=content,
                importance=importance,
                emotion=emotion,
                confidence=confidence,
                status=MemoryStatus.ACTIVE,
                expires_at=expires_at,
                superseded_by=None,
            )

            payload = {
                "category": category.value,
                "importance": importance,
                "content": content,
                "emotion": emotion or "neutral",
                "confidence": confidence,
            }

            try:
                await self._qdrant_service.upsert_memory(new_memory.id, embedding, payload)
                await self._memory_repo.update(
                    session,
                    new_memory.id,
                    embedding_id=new_memory.id,
                )
            except Exception as exc:
                logger.error(f"Failed to insert memory into Qdrant: {exc}")

        logger.info("Finished persisting memories.")

    def _compute_expiry(self, importance: int) -> datetime:
        """
        Compute expiry date based on importance.

        Higher importance = longer retention.
        Formula: now + (importance * decay_days_per_importance) days.
        """
        days = importance * self._settings.memory_decay_days_per_importance
        return datetime.now(timezone.utc) + timedelta(days=days)

    async def archive_expired(self, session: AsyncSession) -> int:
        """
        Mark expired ACTIVE memories as ARCHIVED.
        Returns the count of archived memories.
        """
        from sqlalchemy import select

        now = datetime.now(timezone.utc)
        stmt = select(self._memory_repo._model if hasattr(self._memory_repo, '_model') else None)
        # Use direct query via repository
        from app.database.models import Memory
        stmt = (
            select(Memory.id)
            .where(Memory.status == MemoryStatus.ACTIVE)
            .where(Memory.expires_at.isnot(None))
            .where(Memory.expires_at < now)
        )
        result = await session.execute(stmt)
        expired_ids = [row[0] for row in result.all()]

        for mid in expired_ids:
            await self._memory_repo.update_status(
                session,
                mid,
                status=MemoryStatus.ARCHIVED,
            )

        if expired_ids:
            logger.info(f"Archived {len(expired_ids)} expired memories.")

        return len(expired_ids)
