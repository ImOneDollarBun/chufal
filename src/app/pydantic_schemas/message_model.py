from pydantic import BaseModel, Field, ConfigDict
import datetime
from uuid import UUID

class MessageCreate(BaseModel):
    conversation_id: UUID
    text: str
    author_id: UUID
    message_date: datetime.datetime

class MessageRead(BaseModel):
    id: UUID
    conversation_id: UUID
    author_id: UUID
    text: str
    message_date: datetime.datetime

    model_config = ConfigDict(from_attributes=True)

class ChatMessage(BaseModel):
    id: UUID
    conversation_id: UUID
    author_id: UUID
    author_name: str
    text: str
    message_date: datetime.datetime

    model_config = ConfigDict(from_attributes=True)

class MessageRequest(BaseModel):
    conversation_id: UUID
    limit: int | None = None
    before: datetime.datetime | None = None

