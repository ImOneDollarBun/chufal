from src.database.base import Base

import uuid

from sqlalchemy import String, Integer, Column, DateTime, func, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship


class MessagesTable(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    author_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    text = Column(String, nullable=False)
    message_date = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    password_hash = Column(String, nullable=False)


class Group(Base):
    __tablename__ = "groups"

    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), primary_key=True)
    group_name = Column(String, nullable=False)

class GroupMember(Base):
    __tablename__ = "group_members"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    group_id = Column(UUID(as_uuid=True), ForeignKey("groups.conversation_id"), primary_key=True)

    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    role = Column(String, default="member")

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    is_group = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    messages = relationship(
        "MessagesTable",
        backref="conversation",
        cascade="all, delete-orphan"
    )
    participants = relationship(
        "ConversationParticipant",
        backref="conversation",
        cascade="all, delete-orphan"
    )
    group = relationship(
        "Group",
        backref="conversation",
        uselist=False,
        cascade="all, delete-orphan"
    )

class ConversationParticipant(Base):
    __tablename__ = "conversation_participants"

    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)

    joined_at = Column(DateTime(timezone=True), server_default=func.now())


