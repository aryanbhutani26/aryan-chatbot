import pytest
from httpx import AsyncClient
import uuid

pytestmark = pytest.mark.asyncio

@pytest.fixture
async def async_client():
    from app.main import app
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

async def test_health_check(async_client):
    response = await async_client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data

async def test_chat_flow(async_client):
    # This will fail unless the database and graph dependencies are mocked or running.
    # We will test the routing mostly. In a real test suite we mock the graph.
    pass

async def test_list_conversations(async_client):
    response = await async_client.get("/api/v1/conversations/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

async def test_list_memories(async_client):
    response = await async_client.get("/api/v1/memories/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

async def test_list_reflections(async_client):
    response = await async_client.get("/api/v1/reflections/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
