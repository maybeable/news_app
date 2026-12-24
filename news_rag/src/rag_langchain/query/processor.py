import asyncio
import logging
from dataclasses import dataclass

from langchain_core.embeddings import Embeddings

from rag_langchain.config.query_config import QueryConfig
from rag_langchain.models.embedding import get_embeddings
from rag_langchain.query.hyde import generate_hyde
from rag_langchain.query.similarity import cosine_similarity, has_consistent_conditions

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ProcessedQuery:
    """仅在增强通过校验时提供 HyDE 文本和向量。"""

    original_query: str
    original_vector: list[float]
    hyde_text: str | None = None
    hyde_vector: list[float] | None = None
    similarity: float | None = None
    fallback_reason: str | None = None


async def _prepare_hyde(
    query: str, embeddings: Embeddings, timeout: float
) -> tuple[str | None, list[float] | None, str | None]:
    """仅限制增强分支的耗时，保留原始问题的向量化任务。"""
    try:
        async with asyncio.timeout(timeout):
            text = await generate_hyde(query)
            if not text or len(text) > 100 or text == query:
                return None, None, "invalid_hyde"
            if not has_consistent_conditions(query, text):
                return None, None, "condition_mismatch"
            return text, await embeddings.aembed_query(text), None

    except TimeoutError:
        return None, None, "timeout"
    except Exception as exc:
        logger.warning("HyDE 增强失败，使用原始问题（%s）", type(exc).__name__)
        return None, None, "hyde_error"


async def process_query(query: str) -> ProcessedQuery:
    """并发执行原始问题向量化和 HyDE 增强，供后续召回复用。"""
    query = query.strip()
    if not query:
        raise ValueError("检索问题不能为空。")

    config = QueryConfig()
    embeddings = await asyncio.to_thread(get_embeddings)
    if not config.HYDE_ENABLED:
        vector = await embeddings.aembed_query(query)
        return ProcessedQuery(query, vector, fallback_reason="disabled")

    async with asyncio.TaskGroup() as group:
        original = group.create_task(embeddings.aembed_query(query))
        enhanced = group.create_task(_prepare_hyde(query, embeddings, config.HYDE_TIMEOUT))

    vector = original.result()
    text, hyde_vector, reason = enhanced.result()
    if hyde_vector is None:
        return ProcessedQuery(query, vector, fallback_reason=reason)

    try:
        score = cosine_similarity(vector, hyde_vector)
    except ValueError:
        return ProcessedQuery(query, vector, fallback_reason="invalid_vector")
    if score < config.HYDE_SIMILARITY_THRESHOLD:
        return ProcessedQuery(query, vector, similarity=score, fallback_reason="low_similarity")
    return ProcessedQuery(query, vector, text, hyde_vector, score)
