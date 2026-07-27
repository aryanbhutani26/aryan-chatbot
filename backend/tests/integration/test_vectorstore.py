import asyncio
import uuid
import pytest

from app.vectorstore.embeddings import EmbeddingService
from app.vectorstore.qdrant import QdrantService, create_qdrant_client
from app.core.config import get_settings

pytestmark = pytest.mark.asyncio

@pytest.fixture
def settings():
    return get_settings()

@pytest.fixture
async def qdrant_client():
    client = create_qdrant_client()
    if client is None:
        pytest.skip("Qdrant not configured (QDRANT_URL/QDRANT_API_KEY missing)")
    yield client
    await client.close()

@pytest.fixture
def qdrant_service(qdrant_client):
    return QdrantService(qdrant_client)

@pytest.fixture
def embedding_service():
    return EmbeddingService()

async def test_qdrant_collections(qdrant_service):
    """Test that collections can be ensured."""
    await qdrant_service.ensure_collections()

async def test_upsert_and_search_memory(qdrant_service, embedding_service):
    """Test upserting a memory and searching for it."""
    await qdrant_service.ensure_collections()

    memory_id = uuid.uuid4()
    text = "Papa was a software engineer."
    embedding = await embedding_service.embed(text)
    
    payload = {
        "category": "Identity",
        "importance": 7,
        "content": text
    }

    # Upsert memory
    await qdrant_service.upsert_memory(memory_id, embedding, payload)

    # Search for it
    query = "What did Papa do for a living?"
    query_embedding = await embedding_service.embed(query)
    
    results = await qdrant_service.search_memories(query_embedding, top_k=3, score_threshold=0.5)
    
    # We should find at least our inserted memory
    assert any(res["memory_id"] == str(memory_id) for res in results)
    
    # Cleanup
    await qdrant_service.delete_memory(memory_id)

async def test_upsert_and_search_reflection(qdrant_service, embedding_service):
    """Test upserting a reflection and searching for it."""
    await qdrant_service.ensure_collections()

    reflection_id = uuid.uuid4()
    text = "Papa values hard work and dedication."
    embedding = await embedding_service.embed(text)
    
    payload = {
        "summary": text
    }

    # Upsert reflection
    await qdrant_service.upsert_reflection(reflection_id, embedding, payload)

    # Search for it
    query = "What are Papa's values?"
    query_embedding = await embedding_service.embed(query)
    
    results = await qdrant_service.search_reflections(query_embedding, top_k=3)
    
    # We should find at least our inserted reflection
    assert any(res["reflection_id"] == str(reflection_id) for res in results)
