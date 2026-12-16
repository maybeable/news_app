from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class HistoryAddRequest(BaseModel):
    """添加浏览记录 - 请求体"""

    news_id: int = Field(..., alias="newsId", description="新闻ID")

    model_config = ConfigDict(
        populate_by_name=True   # 允许用 newsId 或 news_id 传参
    )


class HistoryResponse(BaseModel):
    """浏览记录 - 响应数据"""

    id: int
    user_id: int = Field(..., serialization_alias="userId", description="用户ID")
    news_id: int = Field(..., serialization_alias="newsId", description="新闻ID")
    view_time: datetime = Field(..., serialization_alias="viewTime", description="浏览时间")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True    # 允许从 ORM 模型对象创建 Pydantic 实例
    )


class HistoryNewsItemResponse(BaseModel):
    """浏览历史列表项 - 响应数据（新闻信息 + 浏览时间）"""

    id: int
    title: str
    description: Optional[str] = None
    image: Optional[str] = None
    author: Optional[str] = None
    publish_time: datetime = Field(..., serialization_alias="publishTime", description="发布时间")
    category_id: int = Field(..., serialization_alias="categoryId", description="分类ID")
    views: int
    view_time: datetime = Field(..., serialization_alias="viewTime", description="浏览时间")
    history_id: int = Field(..., serialization_alias="historyId", description="历史记录ID（删除单条记录时用）")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class HistoryListResponse(BaseModel):
    """浏览历史列表 - 响应数据"""

    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore", description="是否还有更多数据")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )
