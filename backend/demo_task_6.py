import asyncio
import uuid
import sys
import logging
from pathlib import Path

# Setup simple console logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure backend directory is in path
sys.path.append(str(Path(__file__).parent))

from app.core.config import get_settings
from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService, create_qdrant_client

async def main():
    settings = get_settings()
    if not settings.qdrant_url or not settings.qdrant_api_key:
        logger.error("Missing QDRANT_URL or QDRANT_API_KEY in .env")
        return

    logger.info("Initializing services...")
    embed_service = EmbeddingService()
    client = create_qdrant_client()
    if not client:
        return
        
    qdrant_service = QdrantService(client)
    
    logger.info("Ensuring Qdrant collections exist...")
    await qdrant_service.ensure_collections()

    # Create dummy data
    memory_id = uuid.uuid4()
    text = "Papa's favorite food is Butter Chicken and he loves cooking it on Sundays."
    
    logger.info(f"Generating embedding for text: '{text}'")
    embedding = await embed_service.embed(text)
    
    payload = {
        "memory_id": str(memory_id),
        "category": "Preference",
        "importance": 8,
        "content": text
    }
    
    logger.info("Upserting memory into Qdrant...")
    await qdrant_service.upsert_memory(memory_id, embedding, payload)
    
    query_text = "What does Papa like to eat?"
    logger.info(f"Generating embedding for query: '{query_text}'")
    query_embedding = await embed_service.embed(query_text)
    
    logger.info("Searching memories in Qdrant...")
    results = await qdrant_service.search_memories(query_embedding, top_k=3)
    
    logger.info(f"Found {len(results)} results.")
    for idx, result in enumerate(results):
        logger.info(f"Result {idx + 1}: Score: {result['score']:.4f}, Payload: {result['payload']}")
        
    # Clean up
    logger.info("Cleaning up memory from Qdrant...")
    await qdrant_service.delete_memory(memory_id)
    
    logger.info("Closing Qdrant client...")
    await client.close()

if __name__ == "__main__":
    asyncio.run(main())
