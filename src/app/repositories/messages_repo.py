from sqlalchemy.ext.asyncio import AsyncSession
from src.app.base_models import MessagesTable, User
from src.app.repositories.base_repo import BaseRepository
from sqlalchemy import select


class MessageRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        super().__init__(session, MessagesTable)

    async def add(self, data: dict):
        entity = MessagesTable(**data)
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def get(self, data: dict):
        stmt = (
            select(MessagesTable, User.name)
            .join(User, User.id == MessagesTable.author_id)
            .where(MessagesTable.conversation_id == data["conversation_id"])
            .order_by(MessagesTable.message_date.desc())
            .limit(data["limit"])
        )
        result = await self.session.execute(stmt)
        rows = result.all()
        return rows