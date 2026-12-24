from datetime import datetime
from typing import Optional
from schemas.base import NewsItemBase
from pydantic import BaseModel, ConfigDict, Field

class FavoriteCheckResponse(BaseModel):
    is_favorite: bool = Field(..., alias="isFavorite")


class FavoriteAddRequest(BaseModel):
    """添加收藏 - 请求体"""

    news_id: int = Field(..., alias="newsId", description="新闻ID")

    model_config = ConfigDict(
        populate_by_name=True   # 允许用 newsId 或 news_id 传参
    )


class FavoriteResponse(BaseModel):
    """收藏记录 - 响应数据"""

    id: int
    user_id: int = Field(..., serialization_alias="userId", description="用户ID")
    news_id: int = Field(..., serialization_alias="newsId", description="新闻ID")
    created_at: datetime = Field(..., serialization_alias="createTime", description="收藏时间")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True    # 允许从 ORM 模型对象创建 Pydantic 实例
    )

class FavoriteNewsItemResponse(NewsItemBase):
    favorite_id: int = Field(alias="favoriteId")
    favorite_time: datetime = Field(alias="favoriteTime")


class FavoriteListResponse(BaseModel):

    list: list[FavoriteNewsItemResponse]
    has_more: bool = Field(alias="hasMore")
    total: int
    
    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )
