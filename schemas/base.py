from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional

class NewsItemBase(BaseModel):
    
    id: int
    title: str
    description: Optional[str] = None
    image: Optional[str] = None
    author: Optional[str] = None
    publish_time: datetime = Field(..., serialization_alias="publishTime", description="发布时间")
    category_id: int = Field(..., serialization_alias="categoryId", description="分类ID")
    views: int
    favorite_time: datetime = Field(..., serialization_alias="favoriteTime", description="收藏时间")
    
    model_config = ConfigDict(
            populate_by_name=True,
            from_attributes=True
        )
    
