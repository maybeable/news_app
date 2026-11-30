from fastapi import APIRouter,Depends, Query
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

@router.get("/list")
async def get_news_list(
    category_id: int = Query(..., alias="categoryId", description="新闻分类ID"),
    page: int = 1, 
    page_size: int = Query(10, alias="pageSize", le=100, description="每页新闻数量"),
    db: AsyncSession = Depends(get_database)
):
    offset = (page - 1) * page_size
    news_list = await news.get_news_list(db, category_id, offset, page_size)
    news_count = await news.get_news_count(db, category_id)
    news_has_more = (offset + len(news_list)) < news_count
    return {
        "code": 200,
        "message": "success",
        "data": {
            "news_list": news_list,
            "total": news_count,
            "hasMore": news_has_more
        }
    }