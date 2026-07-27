import pytest
from unittest.mock import AsyncMock, MagicMock
from collections.abc import AsyncGenerator

@pytest.fixture
def mock_session():
    """Returns a mocked SQLAlchemy AsyncSession."""
    session = AsyncMock()
    # Mock context manager behavior if needed
    session.__aenter__.return_value = session
    return session

@pytest.fixture
def mock_llm():
    """Returns a mocked BaseLLM."""
    from app.llm.interface import BaseLLM
    
    class MockLLM(BaseLLM):
        async def generate(self, messages):
            return "Mock response"
            
        async def stream(self, messages):
            yield "Mock"
            yield " response"
            
    return MockLLM()

@pytest.fixture
def mock_qdrant():
    """Returns a mocked QdrantService."""
    qdrant = AsyncMock()
    # default setup
    qdrant.search_memories.return_value = []
    qdrant.search_reflections.return_value = []
    return qdrant
