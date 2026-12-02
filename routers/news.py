from fastapi import APIRouter,Depends, HTTPException, Query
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
            "list": news_list,
            "total": news_count,
            "hasMore": news_has_more
        }
    }

@router.get("/detail")
async def get_news_detail(
    news_id: int = Query(..., alias="id", description="新闻ID"), 
    db: AsyncSession = Depends(get_database)
):
    news_detail = await news.get_news_detail(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")
    
    detail_views = await news.increment_news_views(db, news_detail.id)
    if not detail_views:
        raise HTTPException(status_code=404, detail="新闻不存在")

    related_news = await news.get_news_related(db, news_detail.id, news_detail.category_id)
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": news_detail.id,
            "title": news_detail.title,
            "description": news_detail.description,
            "content": news_detail.content,
            "image": news_detail.image,
            "author": news_detail.author,
            "publish_time": news_detail.publish_time,
            "views": news_detail.views,
            "relatedNews": related_news
        }
    }