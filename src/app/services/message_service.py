from sqlalchemy.ext.asyncio import AsyncSession
from src.app.pydantic_schemas.message_model import MessageRead, MessageCreate, MessageRequest, ChatMessage
from src.app.repositories.messages_repo import MessageRepository
from typing import List


class MessageService:
    def __init__(self, repo: MessageRepository):
        self.repo = repo

    async def create_message(self, dto: MessageCreate) -> MessageRead:
        entity = await self.repo.add(dto.model_dump(exclude_unset=True))
        return MessageRead.model_validate(entity, from_attributes=True)

    async def get_messages(self, dto: MessageRequest) -> List[ChatMessage]:
        entity = await self.repo.get(dto.model_dump(exclude_unset=True))
        return [ChatMessage(
            id=message.id,
            conversation_id=message.conversation_id,
            author_id=message.author_id,
            author_name=username,
            text=message.text,
            message_date=message.message_date
        ) for message, username in entity]
