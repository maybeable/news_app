from pydantic import BaseModel, ConfigDict, Field


# 智能问答请求
class RagChatRequest(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="用户提出的问题"
    )


# 引用的新闻来源
class RagSourceResponse(BaseModel):

    news_id: int = Field(serialization_alias="newsId")
    title: str


# 智能问答响应
class RagChatResponse(BaseModel):

    answer: str
    sources: list[RagSourceResponse] = Field(default_factory=list)