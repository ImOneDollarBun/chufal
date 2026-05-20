from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.pydantic_schemas.user_model import UserCreate, UserLogin, UserOutput
from src.app.repositories.users_repo import UserRepository
from src.app.services.user_service import UserService

from src.database.session import get_db

auth_router = APIRouter(prefix='/auth', tags=['auth'])


@auth_router.post('/login')
async def auth_func(user: UserLogin, session: AsyncSession = Depends(get_db)):
    repo = UserRepository(session)
    service = UserService(repo)

    try:
        result = await service.get_user_by_username(user)
    except ValidationError:
        raise HTTPException(status_code=401, detail="User not found")

    if not result.password_hash == user.password:
        raise HTTPException(status_code=401, detail="Incorrect password or login")

    return UserOutput.model_validate(result, from_attributes=True)

@auth_router.post('/register')
async def register_func(user: UserCreate, session: AsyncSession = Depends(get_db)):
    repo = UserRepository(session)
    service = UserService(repo)

    result = await service.create_user(user)
    await session.commit()

    return UserOutput.model_validate(result, from_attributes=True)