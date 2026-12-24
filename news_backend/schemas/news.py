from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class CategoryResponse(BaseModel):
    """新闻分类 - 响应数据"""

    id: int
    name: str
    sort_order: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)   # 允许从 ORM 模型对象创建 Pydantic 实例


class NewsListItem(BaseModel):
    """新闻列表项 - 响应数据"""

    id: int
    title: str
    description: Optional[str] = None
    content: str
    image: Optional[str] = None
    author: Optional[str] = None
    category_id: int
    views: int
    publish_time: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RelatedNewsItem(BaseModel):
    """相关新闻 - 响应数据"""

    id: int
    title: str
    description: Optional[str] = None
    content: str
    image: Optional[str] = None
    author: Optional[str] = None
    publish_time: datetime
    views: int

    model_config = ConfigDict(from_attributes=True)


class NewsDetailResponse(BaseModel):
    """新闻详情 - 响应数据"""

    id: int
    title: str
    description: Optional[str] = None
    content: str
    image: Optional[str] = None
    author: Optional[str] = None
    publish_time: datetime
    views: int
    related_news: list[RelatedNewsItem] = Field(
        default_factory=list,
        serialization_alias="relatedNews"   # 输出保持驼峰，前端不用改
    )

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )
