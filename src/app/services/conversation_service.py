from typing import List

from src.app.pydantic_schemas.user_model import UserRead, UserOutput
from src.app.repositories.conversation_repo import ConversationRepository
from src.app.pydantic_schemas.conversation_model import (ConversationCreate,
                                                         ConversationRead,
                                                         ConversationParticipantCreate,
                                                         ConversationParticipantRead,
                                                         ConversationGroupRead,
                                                         ConversationGroupCreate,
                                                         GroupMemberCreate,
                                                         GroupMemberRead,)
from uuid import UUID


class ConversationService:
    def __init__(self, repo: ConversationRepository):
        self.repo = repo

    async def create_conversation(self, dto: ConversationCreate):
        entity = await self.repo.add(dto.model_dump())
        return ConversationRead.model_validate(entity, from_attributes=True)

    async def add_participant(self, dto: ConversationParticipantCreate):
        entity = await self.repo.add_conversation_participant(dto.model_dump(exclude_unset=True))
        return ConversationParticipantRead.model_validate(entity, from_attributes=True)

    async def create_group(self, dto: ConversationGroupCreate):
        entity = await self.repo.create_group(dto.model_dump(exclude_unset=True))
        return ConversationGroupRead.model_validate(entity, from_attributes=True)

    async def add_group_member(self, dto: GroupMemberCreate):
        entity = await self.repo.add_group_member(dto.model_dump(exclude_unset=True))
        return GroupMemberRead.model_validate(entity, from_attributes=True)

    async def get_conversation_members(self, dto: str) -> List[UserOutput]:
        entity = await self.repo.get_conversation_members(dto)
        return [UserOutput.model_validate(part, from_attributes=True) for part in entity]

    async def read_conversations(self, dto: str) -> List[ConversationRead]:
        entity = await self.repo.get_chats_by_user_id(dto)
        return [ConversationRead.model_validate(conver) for conver in entity]

    async def delete_conversation(self, dto: str, user_id: str):
        await self.repo.delete_conversation(dto, user_id)