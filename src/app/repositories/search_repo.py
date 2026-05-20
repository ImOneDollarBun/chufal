from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.app.base_models import User
from src.app.repositories.base_repo import BaseRepository


class SearchRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        super().__init__(session, User)

    async def search(self, data: str, limit: int, exclude_id: str = None):
        stmt = (
            select(self.model)
            .where(self.model.username.ilike(f"%{data}%"))
            .where(self.model.id != exclude_id)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.scalars()