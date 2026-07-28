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
    graph: CompiledStateGraph = Depends(get_graph),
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
                detail={"error": {"code": "not_found", "message": "Conversation not found."}},
            )
        conversation_id = request.conversation_id
    else:
        conversation = await conv_repo.create(db, title="New Conversation")
        conversation_id = conversation.id

    structlog.contextvars.bind_contextvars(conversation_id=str(conversation_id))

    # Persist the user message
    await msg_repo.create(
        db,
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=request.user_message,
    )

    # Setup initial state for LangGraph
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
        "metadata": {},
    }

    # Invoke graph
    try:
        final_state = await graph.ainvoke(initial_state)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": {"code": "internal_error", "message": str(exc)}},
        )

    # Persist the assistant message
    assistant_response = final_state.get("assistant_response", "")
    await msg_repo.create(
        db,
        conversation_id=conversation_id,
        role=MessageRole.ASSISTANT,
        content=assistant_response,
    )

    # Update conversation with detected emotion and goal
    detected_emotion = final_state.get("detected_emotion")
    conversation_goal = final_state.get("conversation_goal")

    if detected_emotion:
        await conv_repo.update_emotion(db, conversation_id, detected_emotion)
    if conversation_goal:
        await conv_repo.update_goal(db, conversation_id, conversation_goal)

    # Increment message count
    await conv_repo.increment_message_count(db, conversation_id)

    # Commit all changes
    await db.commit()

    return ChatResponse(
        conversation_id=conversation_id,
        assistant_response=assistant_response,
        extracted_memories=final_state.get("new_memories", []),
        detected_emotion=detected_emotion,
        conversation_goal=conversation_goal,
        node_timings=final_state.get("metadata", {}).get("node_timings", {}),
        input_warnings=final_state.get("metadata", {}).get("input_warnings", []),
    )


import asyncio
import json
from fastapi.responses import StreamingResponse


@router.post("/stream", responses={400: {"model": ErrorResponse}})
async def chat_stream_endpoint(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
    graph: CompiledStateGraph = Depends(get_graph),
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
                detail={"error": {"code": "not_found", "message": "Conversation not found."}},
            )
        conversation_id = request.conversation_id
    else:
        conversation = await conv_repo.create(db, title="New Conversation")
        conversation_id = conversation.id

    await msg_repo.create(
        db,
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=request.user_message,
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
        "metadata": {"stream_queue": stream_queue},
    }

    graph_task = asyncio.create_task(graph.ainvoke(initial_state))

    async def sse_generator():
        try:
            while True:
                token = await stream_queue.get()
                if token is None:
                    break

                yield f"data: {json.dumps({'token': token})}\n\n"

            final_state = await graph_task

            assistant_response = final_state.get("assistant_response", "")
            await msg_repo.create(
                db,
                conversation_id=conversation_id,
                role=MessageRole.ASSISTANT,
                content=assistant_response,
            )

            # Update conversation with detected emotion and goal
            detected_emotion = final_state.get("detected_emotion")
            conversation_goal = final_state.get("conversation_goal")

            if detected_emotion:
                await conv_repo.update_emotion(db, conversation_id, detected_emotion)
            if conversation_goal:
                await conv_repo.update_goal(db, conversation_id, conversation_goal)

            await conv_repo.increment_message_count(db, conversation_id)

            await db.commit()

            yield f"data: {json.dumps({'done': True, 'conversation_id': str(conversation_id)})}\n\n"

        except asyncio.CancelledError:
            graph_task.cancel()
            raise
        except Exception as exc:
            graph_task.cancel()
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"

    return StreamingResponse(sse_generator(), media_type="text/event-stream")
