from datetime import datetime

from src.app.pydantic_schemas.conversation_model import (ConversationCreate, ConversationParticipantCreate,
                                                         ConversationRequest, ConversationGroupCreate, GroupMemberCreate)
from src.app.pydantic_schemas.message_model import MessageRequest
from src.app.pydantic_schemas.websocket_models import ConversationCreateEvent
from src.app.repositories.conversation_repo import ConversationRepository
from src.app.repositories.messages_repo import MessageRepository
from src.app.repositories.users_repo import UserRepository
from src.app.services.conversation_service import ConversationService
from src.app.services.user_service import UserService
from src.database.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from src.app.services.message_service import MessageService

from src.app.api.v1.websocket import manager

from uuid import UUID
from fastapi import APIRouter, Query, Depends, HTTPException


conversation_router = APIRouter(prefix="/conversations", tags=["conversations"])

@conversation_router.get("/chats")
async def get_chats(session: AsyncSession = Depends(get_db), user_id: str = Query(None)):
    repo = ConversationRepository(session)
    service = ConversationService(repo)

    result = await service.read_conversations(user_id)
    return result

@conversation_router.get("/chats/{conversation_id}/members")
async def get_conversation_members(conversation_id: UUID,
                                   session: AsyncSession = Depends(get_db)):
    repo = ConversationRepository(session)
    service = ConversationService(repo)

    results = await service.get_conversation_members(str(conversation_id))
    return results

@conversation_router.post('/create')
async def create_conversation(conversation: ConversationRequest, session: AsyncSession = Depends(get_db)):
    repo = ConversationRepository(session)
    service = ConversationService(repo)

    result = await service.create_conversation(ConversationCreate.model_validate(conversation, from_attributes=True))
    for user_id in conversation.members:
        await service.add_participant(ConversationParticipantCreate(conversation_id=result.id, user_id=user_id))
        await manager.broadcast_to_user(
            str(user_id),
            ConversationCreateEvent(data=result)
        )

    if conversation.is_group:
        group = await service.create_group(ConversationGroupCreate(conversation_id=result.id,
                                                                   group_name=conversation.group_name))
        for user_id in conversation.members:
            await service.add_group_member(GroupMemberCreate(user_id=user_id, group_id=group.conversation_id)) # здесь role

    await session.commit()
    return result

@conversation_router.get('/{conversation_id}/messages')
async def get_conversation_messages(conversation_id: UUID,
                                    limit: int = Query(None),
                                    before: datetime = Query(None),
                                    session: AsyncSession = Depends(get_db)):
    repo = MessageRepository(session)
    service = MessageService(repo)

    messages = await service.get_messages(MessageRequest(
        conversation_id=conversation_id,
        limit=limit,
        before=before,
    ))
    return messages

@conversation_router.delete("/{conversation_id}")
async def delete_chat(conversation_id: str,
                      user_id: str = Query(None),
                      session: AsyncSession = Depends(get_db)):
    repo = ConversationRepository(session)
    service = ConversationService(repo)

    await service.delete_conversation(conversation_id, user_id)
    await session.commit()
