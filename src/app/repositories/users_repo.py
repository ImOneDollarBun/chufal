from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.app.repositories.base_repo import BaseRepository
from src.app.base_models import User


class UserRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        super().__init__(session, User)

    async def add(self, data: dict):
        entity = User(**data)
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def get_user_by_username(self, username):
        stmt = (
            select(User)
            .where(User.username == username)
        )
        result = await self.session.execute(stmt)
        return result.scalar()