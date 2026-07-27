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
    created_at: datetime
    updated_at: datetime
    last_referenced_at: datetime | None

class ReflectionResponse(BaseModel):
    id: uuid.UUID
    summary: str
    generated_at: datetime

class HealthResponse(BaseModel):
    status: str
    database: bool | None = None
    vectorstore: bool | None = None
    llm: bool | None = None

class ErrorResponse(BaseModel):
    error: dict[str, str]
