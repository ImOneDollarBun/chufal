from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession


class BaseRepository:
    def __init__(self, session: AsyncSession, model):
        self.session = session
        self.model = model

    async def get_by_id(self, entity_id):
        stmt = select(self.model).where(self.model.id == entity_id)
        result = await self.session.scalar(stmt)
        return result

    async def delete_by_id(self, entity_id):
        stmt = delete(self.model).where(self.model.id == entity_id)
        await self.session.execute(stmt)

