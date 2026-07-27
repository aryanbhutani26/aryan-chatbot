import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock

from app.memory.manager import MemoryManager
from app.database.models import MemoryCategory, Memory

pytestmark = pytest.mark.asyncio

async def test_persist_new_memory(mock_session, mock_qdrant):
    embed_service = AsyncMock()
    embed_service.embed.return_value = [0.1, 0.2]
    
    memory_repo = AsyncMock()
    new_mem = Memory(id=uuid.uuid4(), category=MemoryCategory.IDENTITY, content="Test", importance=5)
    memory_repo.create.return_value = new_mem
    
    # Qdrant returns no duplicates
    mock_qdrant.search_memories.return_value = []
    
    manager = MemoryManager(embed_service, mock_qdrant, memory_repo)
    
    extracted = [{"category": "Identity", "content": "Test", "importance": 5}]
    await manager.persist_memories(mock_session, extracted)
    
    # Should create in db
    memory_repo.create.assert_called_once()
    # Should upsert in qdrant
    mock_qdrant.upsert_memory.assert_called_once()
    # Should update embedding_id
    memory_repo.update.assert_called_once()

async def test_persist_duplicate_memory(mock_session, mock_qdrant):
    embed_service = AsyncMock()
    embed_service.embed.return_value = [0.1, 0.2]
    
    memory_repo = AsyncMock()
    
    duplicate_id = uuid.uuid4()
    
    # Qdrant returns a duplicate
    mock_qdrant.search_memories.return_value = [{"memory_id": str(duplicate_id), "score": 0.9}]
    
    manager = MemoryManager(embed_service, mock_qdrant, memory_repo)
    
    extracted = [{"category": "Identity", "content": "Test update", "importance": 8}]
    await manager.persist_memories(mock_session, extracted)
    
    # Should NOT create new in db
    memory_repo.create.assert_not_called()
    # Should update existing in db
    memory_repo.update.assert_called_once_with(
        mock_session,
        duplicate_id,
        content="Test update",
        importance=8
    )
    # Should upsert (update) in qdrant
    mock_qdrant.upsert_memory.assert_called_once()
