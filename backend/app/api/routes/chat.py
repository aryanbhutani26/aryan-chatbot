import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from langgraph.graph.state import CompiledStateGraph

from app.api.dependencies.core import get_db, get_graph
from app.schemas.api import ChatRequest, ChatResponse, ErrorResponse
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository
from app.database.models import MessageRole
from app.graph.state import ConversationState

router = APIRouter()

@router.post("/", response_model=ChatResponse, responses={400: {"model": ErrorResponse}})
async def chat_endpoint(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    graph: CompiledStateGraph = Depends(get_graph)
):
    """
    Process a chat message using the LangGraph workflow.
    """
    conv_repo = ConversationRepository()
    msg_repo = MessageRepository()
    
    import structlog
    
    if request.conversation_id:
        conversation = await conv_repo.get_by_id(db, request.conversation_id)
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": {"code": "not_found", "message": "Conversation not found."}}
            )
        conversation_id = request.conversation_id
    else:
        conversation = await conv_repo.create(db, title="New Conversation")
        conversation_id = conversation.id
        
    structlog.contextvars.bind_contextvars(conversation_id=str(conversation_id))
        
    # 2. Persist the user message
    await msg_repo.create(
        db,
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=request.user_message
    )
    
    # 3. Setup initial state for LangGraph
    initial_state: ConversationState = {
        "conversation_id": conversation_id,
        "user_message": request.user_message,
        "conversation_history": [],
        "retrieved_memories": [],
        "reflection_summary": None,
        "system_prompt": "",
        "final_prompt": "",
        "assistant_response": "",
        "new_memories": [],
        "metadata": {}
    }
    
    # 4. Invoke graph
    try:
        final_state = await graph.ainvoke(initial_state)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": {"code": "internal_error", "message": str(exc)}}
        )
        
    # 5. Persist the assistant message
    assistant_response = final_state.get("assistant_response", "")
    await msg_repo.create(
        db,
        conversation_id=conversation_id,
        role=MessageRole.ASSISTANT,
        content=assistant_response
    )
    
    return ChatResponse(
        conversation_id=conversation_id,
        assistant_response=assistant_response,
        extracted_memories=final_state.get("new_memories", [])
    )

import asyncio
import json
from fastapi.responses import StreamingResponse

@router.post("/stream", responses={400: {"model": ErrorResponse}})
async def chat_stream_endpoint(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    graph: CompiledStateGraph = Depends(get_graph)
):
    """
    Process a chat message using the LangGraph workflow with Server-Sent Events (SSE).
    """
    conv_repo = ConversationRepository()
    msg_repo = MessageRepository()
    
    if request.conversation_id:
        conversation = await conv_repo.get_by_id(db, request.conversation_id)
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={"error": {"code": "not_found", "message": "Conversation not found."}}
            )
        conversation_id = request.conversation_id
    else:
        conversation = await conv_repo.create(db, title="New Conversation")
        conversation_id = conversation.id
        
    await msg_repo.create(
        db,
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=request.user_message
    )
    
    stream_queue = asyncio.Queue()
    
    initial_state: ConversationState = {
        "conversation_id": conversation_id,
        "user_message": request.user_message,
        "conversation_history": [],
        "retrieved_memories": [],
        "reflection_summary": None,
        "system_prompt": "",
        "final_prompt": "",
        "assistant_response": "",
        "new_memories": [],
        "metadata": {"stream_queue": stream_queue}
    }
    
    # We create a task to run the graph so we can yield from the queue concurrently
    graph_task = asyncio.create_task(graph.ainvoke(initial_state))
    
    async def sse_generator():
        try:
            while True:
                token = await stream_queue.get()
                if token is None:
                    # End of stream
                    break
                
                # Format: data: {"token": "..."}
                yield f"data: {json.dumps({'token': token})}\n\n"
                
            # Wait for graph to finish so we can return completion event and memories aren't skipped early
            final_state = await graph_task
            
            # Persist assistant message now that stream is complete
            assistant_response = final_state.get("assistant_response", "")
            # We need a new session context here because the request session might be detached, 
            # actually FastAPI injects db which we can use here since the generator is still in request context
            await msg_repo.create(
                db,
                conversation_id=conversation_id,
                role=MessageRole.ASSISTANT,
                content=assistant_response
            )
            # Commit explicitly because we're streaming and db dependency auto-commit might not happen till generator is fully closed
            await db.commit()
            
            yield f"data: {json.dumps({'done': True, 'conversation_id': str(conversation_id)})}\n\n"
            
        except asyncio.CancelledError:
            # Client disconnected
            graph_task.cancel()
            # We don't save the assistant message or run extraction/persistence
            raise
        except Exception as exc:
            graph_task.cancel()
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"
            
    return StreamingResponse(sse_generator(), media_type="text/event-stream")
