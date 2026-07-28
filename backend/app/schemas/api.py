from pydantic import BaseModel, Field
import uuid
from typing import Any
from datetime import datetime


class ChatRequest(BaseModel):
    user_message: str
    conversation_id: uuid.UUID | None = None


class ChatResponse(BaseModel):
    conversation_id: uuid.UUID
    assistant_response: str
    extracted_memories: list[dict[str, Any]] = []
    detected_emotion: str | None = None
    conversation_goal: str | None = None
    node_timings: dict[str, float] = {}
    input_warnings: list[str] = []


class MessageResponse(BaseModel):
    id: uuid.UUID
    conversation_id: uuid.UUID
    role: str
    content: str
    created_at: datetime


class ConversationResponse(BaseModel):
    id: uuid.UUID
    title: str | None
    summary: str | None
    created_at: datetime
    updated_at: datetime
    messages: list[MessageResponse] = []


class MemoryResponse(BaseModel):
    id: uuid.UUID
    category: str
    content: str
    importance: int
    emotion: str | None = None
    confidence: float = 0.8
    status: str = "active"
    created_at: datetime
    updated_at: datetime
    last_referenced_at: datetime | None


class ReflectionResponse(BaseModel):
    id: uuid.UUID
    summary: str
    reflection_type: str = "summary"
    generated_at: datetime


class TimelineEventResponse(BaseModel):
    id: uuid.UUID
    conversation_id: uuid.UUID | None = None
    event_type: str
    title: str
    description: str
    person_involved: str | None = None
    event_date: str | None = None
    importance: int
    emotion: str | None = None
    created_at: datetime


class DeveloperStateResponse(BaseModel):
    conversation_id: uuid.UUID | None = None
    detected_emotion: str | None = None
    conversation_goal: str | None = None
    message_count: int = 0
    active_memory_count: int = 0
    total_memory_count: int = 0
    reflection_count: int = 0
    latest_reflection: str | None = None
    timeline_event_count: int = 0
    recent_timeline_events: list[dict[str, Any]] = []


class HealthResponse(BaseModel):
    status: str
    database: bool | None = None
    vectorstore: bool | None = None
    llm: bool | None = None


class ErrorResponse(BaseModel):
    error: dict[str, str]
