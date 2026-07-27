import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies.core import get_db
from app.schemas.api import ConversationResponse, MessageResponse, ErrorResponse
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.message_repository import MessageRepository

router = APIRouter()

@router.get("/", response_model=list[ConversationResponse])
async def list_conversations(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """List all conversations ordered by creation date."""
    repo = ConversationRepository()
    conversations = await repo.list_all(db, limit=limit, offset=offset)
    
    return [
        ConversationResponse(
            id=c.id,
            title=c.title,
            summary=c.summary,
            created_at=c.created_at,
            updated_at=c.updated_at,
            messages=[]
        ) for c in conversations
    ]

@router.get("/{conversation_id}", response_model=ConversationResponse, responses={404: {"model": ErrorResponse}})
async def get_conversation(
    conversation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get a specific conversation with all its messages."""
    conv_repo = ConversationRepository()
    msg_repo = MessageRepository()
    
    conversation = await conv_repo.get_by_id(db, conversation_id)
    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": {"code": "not_found", "message": "Conversation not found."}}
        )
        
    messages = await msg_repo.get_by_conversation_id(db, conversation_id)
    
    return ConversationResponse(
        id=conversation.id,
        title=conversation.title,
        summary=conversation.summary,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=[
            MessageResponse(
                id=m.id,
                conversation_id=m.conversation_id,
                role=m.role.value,
                content=m.content,
                created_at=m.created_at
            ) for m in messages
        ]
    )

@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT, responses={404: {"model": ErrorResponse}})
async def delete_conversation(
    conversation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a conversation and all its messages."""
    repo = ConversationRepository()
    deleted = await repo.delete(db, conversation_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": {"code": "not_found", "message": "Conversation not found."}}
        )
