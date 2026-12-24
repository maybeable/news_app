from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import news_get_database
from crud import favorite
from models.users import User
from utils.auth import get_current_user
from utils.response import success_response

from schemas.favorite import FavoriteAddRequest, FavoriteCheckResponse, FavoriteListResponse, FavoriteResponse

router = APIRouter(prefix="/api/favorite", tags=["favorite"])


# 检查新闻收藏状态
@router.get("/check")
async def check_news_favorite(
    news_id: int = Query(..., alias="newsId", description="新闻ID"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    is_favorite = await favorite.check_favorite(db, user.id, news_id)

    return success_response(message="success", data=FavoriteCheckResponse(isFavorite=is_favorite))


# 添加收藏
@router.post("/add")
async def add_news_favorite(
    favorite_data: FavoriteAddRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    # 校验是否已收藏，避免触发唯一索引冲突
    already_favorite = await favorite.check_favorite(db, user.id, favorite_data.news_id)
    if already_favorite:
        raise HTTPException(status_code=400, detail="已收藏该新闻，请勿重复收藏")

    new_favorite = await favorite.add_favorite(db, user.id, favorite_data.news_id)

    return success_response(message="收藏成功", data=FavoriteResponse.model_validate(new_favorite))


# 取消收藏
@router.delete("/remove")
async def remove_news_favorite(
    news_id: int = Query(..., alias="newsId", description="新闻ID"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    removed = await favorite.remove_favorite(db, user.id, news_id)
    if not removed:
        raise HTTPException(status_code=404, detail="收藏记录不存在")

    return success_response(message="取消收藏成功", data=None)


# 获取收藏列表
@router.get("/list")
async def get_favorite_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100, alias="pageSize"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    rows, total = await favorite.get_favorite_list(db, user.id, page, page_size)
    favorite_list = [{
        **news.__dict__,
        "favorite_time": favorite_time,
        "favorite_id": favorite_id
    } for news, favorite_time, favorite_id in rows]

    has_more = total > page_size * page
    data = FavoriteListResponse(list=favorite_list, total=total, hasMore=has_more)
    return success_response(message="success", data=data)


# 清空所有收藏
@router.delete("/clear")
async def clear_all_favorites(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(news_get_database)
):
    deleted_count = await favorite.clear_favorites(db, user.id)

    return success_response(message=f"成功删除{deleted_count}条收藏记录", data=None)
