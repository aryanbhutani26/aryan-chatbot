import logging
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_core.messages import SystemMessage, HumanMessage

from app.llm.interface import BaseLLM
from app.prompts.prompt_loader import PromptLoader
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService
from app.repositories.memory_repository import MemoryRepository
from app.repositories.reflection_repository import ReflectionRepository
from app.repositories.conversation_repository import ConversationRepository
from app.core.config import get_settings

logger = logging.getLogger(__name__)

class ReflectionService:
    """Generates reflection summaries over recent memories."""

    def __init__(
        self,
        llm: BaseLLM,
        embed_service: EmbeddingService,
        qdrant_service: QdrantService,
        memory_repo: MemoryRepository,
        reflection_repo: ReflectionRepository,
        conversation_repo: ConversationRepository,
    ):
        self._llm = llm
        self._embed_service = embed_service
        self._qdrant_service = qdrant_service
        self._memory_repo = memory_repo
        self._reflection_repo = reflection_repo
        self._conversation_repo = conversation_repo
        self._settings = get_settings()

    async def maybe_generate_reflection(self, session: AsyncSession) -> None:
        """
        Check if we need to generate a new reflection, and do so if threshold met.
        
        The threshold is based on the number of conversations vs reflections.
        """
        conversations = await self._conversation_repo.list_all(session)
        num_conversations = len(conversations)
        num_reflections = await self._reflection_repo.count(session)
        
        # If we have reached a multiple of the threshold (e.g. 25, 50, 75)
        # and we haven't generated a reflection for it yet.
        expected_reflections = num_conversations // self._settings.reflection_threshold
        
        if expected_reflections > num_reflections:
            logger.info(f"Threshold reached ({num_conversations} convos). Generating reflection...")
            await self.generate_reflection(session)

    async def generate_reflection(self, session: AsyncSession) -> None:
        """
        Fetch recent memories, prompt LLM to summarize, and persist.
        """
        # 1. Fetch recent memories
        # We can fetch the top N most important or recently created memories
        memories = await self._memory_repo.get_all(session, limit=100)
        
        if not memories:
            logger.info("No memories found. Skipping reflection.")
            return
            
        memories_text = "\n".join(f"- [{m.category.value}] {m.content}" for m in memories)
        
        # 2. Call LLM
        prompt = PromptLoader.load("reflection_prompt")
        
        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content=f"Here are the recent memories to summarize:\n{memories_text}")
        ]
        
        try:
            summary = await self._llm.generate(messages)
            summary = summary.strip()
        except Exception as exc:
            logger.error(f"Failed to generate reflection with LLM: {exc}")
            return
            
        if not summary:
            logger.warning("LLM generated an empty reflection.")
            return

        # 3. Store in PostgreSQL
        reflection = await self._reflection_repo.create(session, summary=summary)
        
        # 4. Embed and upsert to Qdrant
        embedding = await self._embed_service.embed(summary)
        payload = {
            "summary": summary
        }
        
        try:
            await self._qdrant_service.upsert_reflection(reflection.id, embedding, payload)
            logger.info(f"Reflection {reflection.id} generated and persisted.")
        except Exception as exc:
            logger.error(f"Failed to upsert reflection to vector store: {exc}")
