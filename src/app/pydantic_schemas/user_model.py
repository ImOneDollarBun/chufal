from pydantic import BaseModel, Field
import datetime
from uuid import UUID


class UserCreate(BaseModel):
    username: str
    name: str
    password: str = Field(alias="password_hash")

    class Config:
        populate_by_name = True

class UserLogin(BaseModel):
    username: str
    password: str

class UserRead(BaseModel):
    id: UUID
    username: str
    name: str
    created_at: datetime.datetime

    password_hash: str

class UserOutput(BaseModel):
    id: UUID
    username: str
    name: str
    created_at: datetime.datetime