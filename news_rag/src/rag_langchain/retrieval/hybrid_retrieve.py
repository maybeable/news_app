import asyncio
import logging

from langchain_chroma import Chroma
from langchain_core.documents import Document

from rag_langchain.config.query_config import RetrievalConfig
from rag_langchain.query import ProcessedQuery
from rag_langchain.retrieval.retrieve import retrieve_by_vector

logger = logging.getLogger(__name__)


def merge_documents(
    *results: list[tuple[Document, float]],
) -> list[tuple[Document, float]]:
    """同一子文档保留最高相似度，按相似度降序返回，平分时保持原顺序。"""
    merged = {}
    for hits in results:
        for doc, score in hits:
            parent_id = doc.metadata.get("parent_id")
            chunk_index = doc.metadata.get("chunk_index")
            if parent_id is not None and chunk_index is not None:
                key = ("chunk", parent_id, chunk_index)
            elif doc.id is not None:
                key = ("id", doc.id)
            else:
                key = ("text", parent_id, doc.metadata.get("source"), doc.page_content)

            if key not in merged or score > merged[key][1]:
                merged[key] = (doc, score)

    return sorted(merged.values(), key=lambda hit: hit[1], reverse=True)


async def hybrid_retrieve(
    vector_store: Chroma,
    query: ProcessedQuery,
    k: int | None = None,
    threshold: float | None = None,
    *,
    hyde_timeout: float | None = None,
) -> list[tuple[Document, float]]:
    """按配置分别召回两路候选，显式传入 k 时两路各取最多 k 条。"""
    config = RetrievalConfig.for_request(k, threshold, hyde_timeout)
    threshold = config.RETRIEVAL_SIMILARITY_THRESHOLD
    original = retrieve_by_vector(
        vector_store, query.original_vector, config.ORIGINAL_TOP_K, threshold
    )
    if query.hyde_vector is None:
        return merge_documents(await original)

    async def retrieve_hyde(vector: list[float]) -> list[tuple[Document, float]]:
        # 只限制额外的向量检索，原始查询失败时仍向上层报告错误。
        try:
            async with asyncio.timeout(config.HYDE_RETRIEVAL_TIMEOUT):
                return await retrieve_by_vector(
                    vector_store, vector, config.HYDE_TOP_K, threshold
                )
        except TimeoutError:
            logger.warning("HyDE 召回超时，仅使用原始查询结果。")
        except Exception as exc:
            logger.warning("HyDE 召回失败，仅使用原始查询结果（%s）", type(exc).__name__)
        return []

    original_docs, hyde_docs = await asyncio.gather(
        original, retrieve_hyde(query.hyde_vector)
    )
    return merge_documents(original_docs, hyde_docs)
