from fastapi import APIRouter,Depends
from crud import news
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_config import get_database

router = APIRouter(prefix="/api/news", tags=["news"])

@router.get("/categories")
async def get_categories(skip: int=0, limit: int=100, db: AsyncSession = Depends(get_database)):
    categories = await news.get_categories(db, skip, limit)
    return {
        "code": 200,
        "message": "success",
        "data": categories
    }