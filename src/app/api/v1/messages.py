from fastapi import APIRouter, Depends

from src.app.pydantic_schemas.message_model import MessageRead, MessageCreate
from src.app.repositories.messages_repo import MessageRepository
from src.app.repositories.users_repo import UserRepository
from src.app.services.user_service import UserService
from src.database.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.services.message_service import MessageService


messages_router = APIRouter()

@messages_router.get("/messages")
async def get_messages_func(session: AsyncSession = Depends(get_db)):
    return None

@messages_router.post("/add_message")
async def add_message_func(message: MessageCreate, session: AsyncSession = Depends(get_db)):
    repo = MessageRepository(session)
    service = MessageService(repo)
    result = await service.create_message(message)
    await session.commit()

    return result


