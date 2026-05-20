from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy import select, and_, case
from sqlalchemy.orm import aliased
from sqlalchemy.ext.asyncio import AsyncSession

from src.app.repositories.base_repo import BaseRepository
from src.app.base_models import Conversation, ConversationParticipant, Group, GroupMember, User


class ConversationRepository(BaseRepository):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Conversation)

    async def add(self, data: dict):
        entity = Conversation(**data)
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def add_conversation_participant(self, data: dict):
        entity = ConversationParticipant(**data)
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def create_group(self, data: dict):
        entity = Group(**data)
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def add_group_member(self, data: dict):
        entity = GroupMember(**data)
        self.session.add(entity)
        await self.session.flush()
        return entity

    async def get_conversation_members(self, conversation_id: str):
        stmt = (
            select(User)
            .join(ConversationParticipant, ConversationParticipant.user_id == User.id)
            .where(ConversationParticipant.conversation_id == conversation_id)
        )

        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def delete_conversation(self, dto: str, user_id: str):
        conversation = await self.session.get(Conversation, dto)

        if not conversation:
            return

        if not conversation.is_group:
            await self.session.delete(conversation)

        else:
            result = await self.session.execute(
                select(ConversationParticipant)
                .where(
                    ConversationParticipant.user_id == user_id,
                    ConversationParticipant.conversation_id == dto
                )
            )
            conv_participant = result.scalar_one_or_none()

            if conv_participant:
                await self.session.delete(conv_participant)

        await self.session.flush()

    async def get_chats_by_user_id(self, user_id: str):
        cp_self = aliased(ConversationParticipant)
        cp_other = aliased(ConversationParticipant)
        other_user = aliased(User)

        stmt = (
            select(
                Conversation.id,
                Conversation.is_group,
                Conversation.created_at,

                # 👇 главное поле
                case(
                    (
                        Conversation.is_group == True,
                        Group.group_name,
                    ),
                    else_=other_user.name,
                ).label("name"),

                other_user.id.label("other_user_id"),
                other_user.username.label("other_username"),
            )

            # пользователь состоит в разговоре
            .join(
                cp_self,
                cp_self.conversation_id == Conversation.id,
            )
            .where(cp_self.user_id == user_id)

            # группа
            .outerjoin(
                Group,
                Group.conversation_id == Conversation.id,
            )

            # второй участник private-чата
            .outerjoin(
                cp_other,
                and_(
                    cp_other.conversation_id == Conversation.id,
                    cp_other.user_id != user_id,
                ),
            )

            .outerjoin(
                other_user,
                other_user.id == cp_other.user_id,
            )

            # защита от дублей
            .group_by(
                Conversation.id,
                Conversation.is_group,
                Conversation.created_at,
                Group.group_name,
                other_user.id,
                other_user.username,
                other_user.name,
            )

            .order_by(Conversation.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return result.mappings().all()