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
from app.database.models import ReflectionType
from app.memory.insight_extractor import InsightExtractor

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
        """
        conversations = await self._conversation_repo.list_all(session)
        num_conversations = len(conversations)
        num_reflections = await self._reflection_repo.count(session)

        expected_reflections = num_conversations // self._settings.reflection_threshold

        if expected_reflections > num_reflections:
            logger.info(f"Threshold reached ({num_conversations} convos). Generating reflection...")
            await self.generate_reflection(session)

    async def generate_reflection(self, session: AsyncSession) -> None:
        """
        Fetch recent memories, prompt LLM to generate a structured 3-section
        reflection, parse it, and persist.
        """
        memories = await self._memory_repo.get_all(session, limit=100)

        if not memories:
            logger.info("No memories found. Skipping reflection.")
            return

        memories_text = "\n".join(
            f"- [{m.category.value}] {m.content} "
            f"(emotion={m.emotion or 'neutral'}, importance={m.importance})"
            for m in memories
        )

        prompt = PromptLoader.load("reflection_prompt")

        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content=f"Here are the recent memories to analyze:\n{memories_text}"),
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

        # Parse the structured reflection
        parsed = InsightExtractor.parse_reflection(summary)

        # Store the full reflection as INSIGHT type (it contains actionable insights)
        reflection_type = ReflectionType.INSIGHT if parsed.get("actionable_insights") else ReflectionType.SUMMARY

        reflection = await self._reflection_repo.create(
            session,
            summary=summary,
            reflection_type=reflection_type,
        )

        # Build enriched payload with parsed sections
        payload = {
            "summary": summary,
            "reflection_type": reflection_type.value,
            "emotional_patterns": parsed.get("emotional_patterns", []),
            "actionable_insights": parsed.get("actionable_insights", []),
            "summary_text": parsed.get("summary", ""),
        }

        embedding = await self._embed_service.embed(summary)

        try:
            await self._qdrant_service.upsert_reflection(reflection.id, embedding, payload)
            logger.info(
                f"Reflection {reflection.id} generated ({reflection_type.value}): "
                f"{len(parsed.get('emotional_patterns', []))} patterns, "
                f"{len(parsed.get('actionable_insights', []))} insights."
            )
        except Exception as exc:
            logger.error(f"Failed to upsert reflection to vector store: {exc}")
