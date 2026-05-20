from fastapi import APIRouter, Request, Query, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.session import get_db

from src.app.repositories.search_repo import SearchRepository
from src.app.services.search_service import SearchService

search_router = APIRouter()

@search_router.get('/search')
async def search(session: AsyncSession = Depends(get_db),
                 query: str = Query(),
                 limit: int = Query(default=10),
                 excludeId: str = Query(default=None),):
    repo = SearchRepository(session)
    service = SearchService(repo)

    result = await service.search(query, limit, excludeId)
    return result