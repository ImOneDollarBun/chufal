from html.entities import entitydefs

from src.app.repositories.users_repo import UserRepository
from src.app.pydantic_schemas.user_model import UserRead, UserCreate, UserLogin

from src.app.base_models import User

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def create_user(self, dto: UserCreate):
        entity = await self.repo.add(dto.model_dump(by_alias=True))
        return UserRead.model_validate(entity, from_attributes=True)

    async def get_user_by_username(self, dto: UserLogin):
        entity = await self.repo.get_user_by_username(dto.username)
        return UserRead.model_validate(entity, from_attributes=True)