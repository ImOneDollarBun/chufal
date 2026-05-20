from pydantic import BaseModel
from uuid import UUID

class SearchUserRead(BaseModel):
    id: UUID
    username: str
    name: str