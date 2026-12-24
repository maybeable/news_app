"""新闻 Query 改写、语义校验和向量召回配置。所有超时均以秒为单位。"""

from typing import Annotated, Self

from pydantic import Field, PositiveInt, SecretStr
from pydantic_settings import BaseSettings

Timeout = Annotated[float, Field(gt=0, allow_inf_nan=False)]
Similarity = Annotated[float, Field(ge=-1, le=1)]


class RewriteConfig(BaseSettings):
    """仅在初始化百炼客户端时读取，普通检索不需要密钥。"""

    QWEN_API_KEY: SecretStr = Field(default=SecretStr(""), repr=False)
    QWEN_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    REWRITE_TEMPERATURE: float = Field(default=0.1, ge=0, le=2)
    REWRITE_MAX_TOKENS: PositiveInt = 128
    REWRITE_TIMEOUT: Timeout = 1.5


class QueryConfig(BaseSettings):
    """HyDE 生成、关键条件校验和增强向量化共用一个时间预算。"""

    HYDE_ENABLED: bool = True
    HYDE_TIMEOUT: Timeout = 1.5
    HYDE_SIMILARITY_THRESHOLD: Similarity = 0.75


class RetrievalConfig(BaseSettings):
    """原始和增强两路分别设置召回数量，共用文档相似度阈值。"""

    ORIGINAL_TOP_K: PositiveInt = 10
    HYDE_TOP_K: PositiveInt = 10
    RETRIEVAL_SIMILARITY_THRESHOLD: Similarity = 0.5
    HYDE_RETRIEVAL_TIMEOUT: Timeout = 1.5

    @classmethod
    def for_request(
        cls,
        k: int | None = None,
        threshold: float | None = None,
        hyde_timeout: float | None = None,
    ) -> Self:
        """显式参数优先于环境变量，传入 k 时两路沿用同一数量。"""
        overrides = {}
        if k is not None:
            overrides.update(ORIGINAL_TOP_K=k, HYDE_TOP_K=k)
        if threshold is not None:
            overrides["RETRIEVAL_SIMILARITY_THRESHOLD"] = threshold
        if hyde_timeout is not None:
            overrides["HYDE_RETRIEVAL_TIMEOUT"] = hyde_timeout
        return cls(**overrides)
