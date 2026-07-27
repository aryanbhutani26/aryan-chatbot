import asyncio
import sys
import logging
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

# Setup simple console logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sys.path.append(str(Path(__file__).parent))

from app.memory.extractor import MemoryExtractor
from app.memory.scorer import MemoryScorer
from app.memory.manager import MemoryManager
from app.memory.retriever import MemoryRetriever
from app.vectorstore.embeddings import EmbeddingService
from app.llm.interface import BaseLLM
from app.database.models import MemoryCategory, Memory
import uuid

class MockLLM(BaseLLM):
    async def generate(self, messages):
        return '''
        [
            {"category": "Preference", "content": "Papa loves playing cricket.", "importance": 7}
        ]
        '''
    async def stream(self, messages):
        pass

async def main():
    logger.info("Initializing mock services for Task 7 Demo...")
    
    llm = MockLLM()
    extractor = MemoryExtractor(llm)
    
    logger.info("1. Extracting memory from conversation turn...")
    extracted = await extractor.extract("I remember Papa used to love playing cricket.")
    logger.info(f"Extracted: {extracted}")
    
    if extracted:
        scored_importance = MemoryScorer.score(extracted[0]['category'], extracted[0]['content'], extracted[0]['importance'])
        extracted[0]['importance'] = scored_importance
        logger.info(f"After scoring: {extracted}")

if __name__ == "__main__":
    asyncio.run(main())
