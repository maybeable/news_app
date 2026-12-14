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
    view_time: datetime = Field(..., serialization_alias="createTime", description="浏览时间")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True    # 允许从 ORM 模型对象创建 Pydantic 实例
    )


class HistoryNewsItemResponse(BaseModel):
    """浏览历史列表项 - 响应数据"""

    id: int = Field(..., description="浏览记录ID")
    news_id: int = Field(..., serialization_alias="newsId", description="新闻ID")
    title: str = Field(..., description="新闻标题")
    cover: Optional[str] = Field(None, description="新闻封面")
    view_time: datetime = Field(..., serialization_alias="createTime", description="浏览时间")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )


class HistoryListResponse(BaseModel):
    """浏览历史列表 - 响应数据"""

    list: list[HistoryNewsItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )
