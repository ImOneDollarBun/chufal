from pydantic import BaseModel, ConfigDict
from src.app.pydantic_schemas.message_model import MessageRead, MessageCreate
from src.app.pydantic_schemas.conversation_model import ConversationRead


class WsEvent(BaseModel):
    event: str
    data: dict

class NewMessageEvent(BaseModel):
    event: str = "new_message"
    data: MessageRead

class ConversationCreateEvent(BaseModel):
    event: str = "conversation_create"
    data: ConversationRead