"""
Developer Dashboard API routes.

Exposes internal graph state, node timings, memory statistics,
emotion arc, and safety event logs for debugging and monitoring.
"""

import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.core import get_db
from app.schemas.api import DeveloperStateResponse, ErrorResponse
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.memory_repository import MemoryRepository
from app.repositories.reflection_repository import ReflectionRepository
from app.repositories.timeline_repository import TimelineRepository
from app.database.models import MemoryStatus

router = APIRouter()


@router.get(
    "/conversations",
    responses={500: {"model": ErrorResponse}},
)
async def list_conversations(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """Return all conversations with key metadata for the admin panel."""
    conv_repo = ConversationRepository()

    conversations = await conv_repo.list_all(db, limit=limit, offset=offset)
    total = await conv_repo.count(db)

    return {
        "total": total,
        "conversations": [
            {
                "id": str(c.id),
                "title": c.title,
                "current_emotion": c.current_emotion,
                "conversation_goal": c.conversation_goal,
                "message_count": c.message_count or 0,
                "created_at": c.created_at.isoformat(),
                "updated_at": c.updated_at.isoformat(),
            }
            for c in conversations
        ],
    }


@router.get(
    "/state/{conversation_id}",
    response_model=DeveloperStateResponse,
    responses={404: {"model": ErrorResponse}},
)
async def get_conversation_state(
    conversation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Return the current developer-facing state for a conversation.
    Includes emotion, goal, message count, memory stats, timeline events.
    """
    conv_repo = ConversationRepository()
    memory_repo = MemoryRepository()
    reflection_repo = ReflectionRepository()
    timeline_repo = TimelineRepository()

    conversation = await conv_repo.get_by_id(db, conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": {"code": "not_found", "message": "Conversation not found."}},
        )

    active_count = await memory_repo.get_active_count(db)
    total_count = await memory_repo.get_total_count(db)
    reflection_count = await reflection_repo.count(db)
    latest_reflection = await reflection_repo.get_latest(db)
    timeline_count = await timeline_repo.count(db)
    recent_events = await timeline_repo.get_recent(db, limit=5)

    return DeveloperStateResponse(
        conversation_id=conversation_id,
        detected_emotion=conversation.current_emotion,
        conversation_goal=conversation.conversation_goal,
        message_count=conversation.message_count or 0,
        active_memory_count=active_count,
        total_memory_count=total_count,
        reflection_count=reflection_count,
        latest_reflection=latest_reflection.summary if latest_reflection else None,
        timeline_event_count=timeline_count,
        recent_timeline_events=[
            {
                "event_type": e.event_type,
                "title": e.title,
                "description": e.description[:120],
                "importance": e.importance,
                "created_at": e.created_at.isoformat(),
            }
            for e in recent_events
        ],
    )


@router.get(
    "/graph-info",
    responses={500: {"model": ErrorResponse}},
)
async def get_graph_info():
    """
    Return metadata about the compiled LangGraph workflow.
    Includes node names, edge structure, and configuration.
    """
    from app.graph.builder import build_graph
    from app.core.config import get_settings

    settings = get_settings()

    try:
        graph = build_graph()
        graph_nodes = list(graph.get_graph().nodes)
        graph_edges = [
            {"source": e.source, "target": e.target}
            for e in graph.get_graph().edges
        ]
    except Exception:
        graph_nodes = []
        graph_edges = []

    return {
        "nodes": graph_nodes,
        "edges": graph_edges,
        "config": {
            "memory_decay_days_per_importance": settings.memory_decay_days_per_importance,
            "caring_message_interval": settings.caring_message_interval,
            "self_critique_interval": settings.self_critique_interval,
            "reflection_threshold": settings.reflection_threshold,
            "max_emotion_regen_attempts": settings.max_emotion_regen_attempts,
            "memory_retrieval_top_k": settings.memory_retrieval_top_k,
        },
    }


@router.get(
    "/memory-stats",
    responses={500: {"model": ErrorResponse}},
)
async def get_memory_stats(
    db: AsyncSession = Depends(get_db),
):
    """Return aggregate memory statistics."""
    memory_repo = MemoryRepository()

    active = await memory_repo.get_active_count(db)
    total = await memory_repo.get_total_count(db)

    from sqlalchemy import select, func
    from app.database.models import Memory, MemoryCategory

    # Count by category
    category_counts = {}
    for cat in MemoryCategory:
        stmt = (
            select(func.count())
            .select_from(Memory)
            .where(Memory.category == cat)
            .where(Memory.status == MemoryStatus.ACTIVE)
        )
        result = await db.execute(stmt)
        category_counts[cat.value] = result.scalar_one() or 0

    # Count superseded
    stmt = (
        select(func.count())
        .select_from(Memory)
        .where(Memory.status == MemoryStatus.SUPERSEDED)
    )
    result = await db.execute(stmt)
    superseded = result.scalar_one() or 0

    # Count archived
    stmt = (
        select(func.count())
        .select_from(Memory)
        .where(Memory.status == MemoryStatus.ARCHIVED)
    )
    result = await db.execute(stmt)
    archived = result.scalar_one() or 0

    return {
        "active": active,
        "superseded": superseded,
        "archived": archived,
        "total": total,
        "by_category": category_counts,
    }
