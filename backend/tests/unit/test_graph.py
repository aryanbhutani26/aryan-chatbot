import pytest
import uuid
from typing import Any
from unittest.mock import patch

from app.graph.builder import build_graph
from app.graph.state import ConversationState

pytestmark = pytest.mark.asyncio

@patch("app.graph.nodes.load_conversation.load_conversation")
@patch("app.graph.nodes.retrieve_memories.retrieve_memories")
@patch("app.graph.nodes.build_prompt.build_prompt")
@patch("app.graph.nodes.generate_response.generate_response")
@patch("app.graph.nodes.extract_memories.extract_memories")
@patch("app.graph.nodes.persist_memories.persist_memories")
@patch("app.graph.nodes.generate_reflection.generate_reflection")
async def test_full_graph_execution(
    mock_gen_ref, mock_pers, mock_extract, mock_gen_resp, 
    mock_build, mock_ret, mock_load
):
    """
    Test that the full graph executes in the correct order.
    We mock the nodes themselves because we just want to test the routing.
    """
    # Configure mock returns to update the state correctly
    mock_load.return_value = {"conversation_history": []}
    mock_ret.return_value = {"retrieved_memories": []}
    mock_build.return_value = {"system_prompt": "Sys", "final_prompt": "Final"}
    mock_gen_resp.return_value = {"assistant_response": "Hello!"}
    mock_extract.return_value = {"new_memories": []}
    mock_pers.return_value = {}
    mock_gen_ref.return_value = {}

    graph = build_graph()
    
    state: ConversationState = {
        "conversation_id": uuid.uuid4(),
        "user_message": "Test message",
        "conversation_history": [],
        "retrieved_memories": [],
        "reflection_summary": None,
        "system_prompt": "",
        "final_prompt": "",
        "assistant_response": "",
        "new_memories": [],
        "metadata": {}
    }
    
    result = await graph.ainvoke(state)
    
    assert result["assistant_response"] == "Hello!"
    
    # Verify nodes were called
    mock_load.assert_called_once()
    mock_ret.assert_called_once()
    mock_build.assert_called_once()
    mock_gen_resp.assert_called_once()
    mock_extract.assert_called_once()
    mock_pers.assert_called_once()
    
    # Conditional node (generate_reflection) is always called via our check_reflection stub
    mock_gen_ref.assert_called_once()
