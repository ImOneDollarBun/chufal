from src.app.pydantic_schemas.user_model import UserCreate
from src.app.repositories.messages_repo import MessageRepository
from src.app.repositories.users_repo import UserRepository
from src.app.services.user_service import UserService
from src.database.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Query, HTTPException
from src.app.services.message_service import MessageService


users_router = APIRouter()

@users_router.post("/registration")
async def create_user_func(user: UserCreate, session: AsyncSession = Depends(get_db)):
    repo = UserRepository(session)
    service = UserService(repo)

    result = await service.create_user(user)
    await session.commit()

    return result