import pytest
import json
from unittest.mock import AsyncMock, patch

from app.memory.extractor import MemoryExtractor

pytestmark = pytest.mark.asyncio

async def test_extract_valid_memories():
    class MockLLM:
        async def generate(self, messages):
            return '''```json
[
  {"category": "Identity", "content": "Papa was a software engineer.", "importance": 8}
]
```'''
            
    extractor = MemoryExtractor(MockLLM())
    result = await extractor.extract("Papa was a software engineer.", "Oh really?")
    
    assert len(result) == 1
    assert result[0]["category"] == "Identity"
    assert result[0]["content"] == "Papa was a software engineer."
    assert result[0]["importance"] == 8

async def test_extract_invalid_json():
    class MockLLM:
        async def generate(self, messages):
            return "This is not JSON at all."
            
    extractor = MemoryExtractor(MockLLM())
    result = await extractor.extract("Something random.")
    
    assert result == []

async def test_extract_empty_list():
    class MockLLM:
        async def generate(self, messages):
            return "[]"
            
    extractor = MemoryExtractor(MockLLM())
    result = await extractor.extract("Something random.")
    
    assert result == []
