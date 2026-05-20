from datetime import datetime
from typing import List

from pydantic import BaseModel, Field
from uuid import UUID

class ConversationCreate(BaseModel):
    is_group: bool

class ConversationRequest(BaseModel):
    is_group: bool
    author_id: UUID
    recipient_id: UUID | None = None
    members: List[UUID] | None = None
    group_name: str | None = None


class ConversationRead(BaseModel):
    id: UUID
    is_group: bool
    name: str | None = None
    group_name: str | None = None
    created_at: datetime

class ConversationParticipantCreate(BaseModel):
    conversation_id: UUID
    user_id: UUID

class ConversationParticipantRead(BaseModel):
    conversation_id: UUID
    user_id: UUID
    joined_at: datetime

class ConversationGroupRead(BaseModel):
    conversation_id: UUID
    group_name: str

class ConversationGroupCreate(BaseModel):
    conversation_id: UUID
    group_name: str

class GroupMemberCreate(BaseModel):
    user_id: UUID
    group_id: UUID
    role: str = 'member'

class GroupMemberRead(BaseModel):
    user_id: UUID
    group_id: UUID
    role: str = 'member'
    joined_at: datetime