from fastapi import APIRouter,Depends, HTTPException, Query
from crud import news_cache
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_config import news_get_database

from schemas.news import CategoryResponse, NewsListItem, NewsDetailResponse, RelatedNewsItem
from utils.response import success_response

router = APIRouter(prefix="/api/news", tags=["news"])

@router.get("/categories")
async def get_categories(skip: int=0, limit: int=100, db: AsyncSession = Depends(news_get_database)):
    categories = await news_cache.get_categories(db, skip, limit)
    return success_response(
        message="success",
        data=[CategoryResponse.model_validate(category) for category in categories]
    )

@router.get("/list")
async def get_news_list(
    category_id: int = Query(..., alias="categoryId", description="新闻分类ID"),
    page: int = 1, 
    page_size: int = Query(10, alias="pageSize", le=100, description="每页新闻数量"),
    db: AsyncSession = Depends(news_get_database)
):
    offset = (page - 1) * page_size
    news_list = await news_cache.get_news_list(db, category_id, offset, page_size)
    news_count = await news_cache.get_news_count(db, category_id)
    news_has_more = (offset + len(news_list)) < news_count
    return success_response(
        message="success",
        data={
            "list": [NewsListItem.model_validate(item) for item in news_list],
            "total": news_count,
            "hasMore": news_has_more
        }
    )

@router.get("/detail")
async def get_news_detail(
    news_id: int = Query(..., alias="id", description="新闻ID"), 
    db: AsyncSession = Depends(news_get_database)
):
    news_detail = await news_cache.get_news_detail(db, news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")
    
    detail_views = await news_cache.increment_news_views(db, news_detail.id)
    if not detail_views:
        raise HTTPException(status_code=404, detail="新闻不存在")

    related_news = await news_cache.get_news_related(db, news_detail.id, news_detail.category_id)

    detail_data = NewsDetailResponse.model_validate(news_detail)
    detail_data.related_news = [RelatedNewsItem.model_validate(item) for item in related_news]

    return success_response(message="success", data=detail_data)
