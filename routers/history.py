from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_database
from crud import history, news
from models.users import User
from utils.auth import get_current_user
from utils.response import success_response

from schemas.history import (
    HistoryAddRequest,
    HistoryListResponse,
    HistoryNewsItemResponse,
    HistoryResponse
)

router = APIRouter(prefix="/api/history", tags=["history"])


# 添加浏览记录
@router.post("/add")
async def add_history(
    history_data: HistoryAddRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    # 校验新闻是否存在
    news_detail = await news.get_news_detail(db, history_data.news_id)
    if not news_detail:
        raise HTTPException(status_code=404, detail="新闻不存在")

    # 重复浏览同一新闻时只更新浏览时间，不新增记录
    record = await history.add_or_update_history(db, user.id, history_data.news_id)
    data = HistoryResponse.model_validate(record)
    return success_response(message="添加成功",data=data)


# 获取浏览历史列表
@router.get("/list")
async def get_history_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, alias="pageSize", description="每页数量"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_database)
):
    # 只查当前登录用户自己的浏览历史，不接受客户端传 userId
    rows, total = await history.get_history_list(db, user.id, page, page_size)

    history_list = [
    HistoryNewsItemResponse(
        id=news_id,
        history_id=history_id,
        title=title,
        image=image,
        author=author,
        publish_time=publish_time,
        view_time=view_time,
    )
    for news_id, title, image, author, publish_time, view_time, history_id in rows
]
    has_more = total > page_size * page
    data = HistoryListResponse(list=history_list, total=total, hasMore=has_more,)
    return success_response(message="获取浏览历史成功", data=data)
