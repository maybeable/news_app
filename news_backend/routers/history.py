from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import news_get_database
from crud import history, news_cache
from models.users import User
from schemas.history import (
    HistoryAddRequest,
    HistoryListResponse,
    HistoryNewsItemResponse,
    HistoryResponse,
)
from utils.auth import get_current_user
from utils.response import success_response

router = APIRouter(prefix="/api/history", tags=["history"])


# 添加浏览记录
@router.post("/add")
async def add_history(
    data: HistoryAddRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    # 校验新闻是否存在，避免外键冲突导致 500
    news_exists = await news_cache.get_news_detail(db, data.news_id)
    if not news_exists:
        raise HTTPException(status_code=404, detail="新闻不存在")

    new_history = await history.add_history(db, user.id, data.news_id)

    return success_response(message="添加成功", data=HistoryResponse.model_validate(new_history))


# 获取浏览历史列表
@router.get("/list")
async def get_history_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, alias="pageSize", description="每页条数"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    rows, total = await history.get_history_list(db, user.id, page, page_size)

    history_list = [
        HistoryNewsItemResponse(
            id=news_item.id,
            title=news_item.title,
            description=news_item.description,
            image=news_item.image,
            author=news_item.author,
            publish_time=news_item.publish_time,
            category_id=news_item.category_id,
            views=news_item.views,
            view_time=view_time,
            history_id=history_id
        ) for news_item, view_time, history_id in rows
    ]

    has_more = total > page_size * page
    data = HistoryListResponse(list=history_list, total=total, has_more=has_more)

    return success_response(message="success", data=data)


# 删除单条浏览记录
@router.delete("/delete/{history_id}")
async def delete_history(
    history_id: int = Path(..., ge=1, description="历史记录ID"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    deleted = await history.delete_history(db, user.id, history_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="浏览记录不存在")

    return success_response(message="删除成功", data=None)

# 清空浏览记录
@router.delete("/clear")
async def clear_history(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    await history.clear_history(db, user.id)

    return success_response(message="清空成功", data=None)