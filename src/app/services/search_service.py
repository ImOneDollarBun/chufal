from typing import List

from src.app.repositories.search_repo import SearchRepository
from src.app.pydantic_schemas.search_model import SearchUserRead


class SearchService:
    def __init__(self, repo: SearchRepository):
        self.repo = repo

    async def search(self, query: str, limit: int = 100, exclude_id: str = None) -> List[SearchUserRead]:
        result = await self.repo.search(query, limit, exclude_id)
        return [SearchUserRead.model_validate(user, from_attributes=True) for user in result]