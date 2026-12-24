import asyncio

from langchain_chroma import Chroma
from langchain_core.documents import Document

from rag_langchain.config.query_config import RetrievalConfig


async def retrieve_documents(
    vector_store: Chroma, query: str, k: int
) -> list[tuple[Document, float]]:
    """按文本召回，沿用原接口的余弦距离，越小越相关。"""
    return await vector_store.asimilarity_search_with_score(query=query, k=k)


async def retrieve_by_vector(
    vector_store: Chroma,
    vector: list[float],
    k: int | None = None,
    threshold: float | None = None,
) -> list[tuple[Document, float]]:
    """复用已计算的向量，从余弦索引召回，返回相似度不低于阈值的切片。"""
    # 双路召回已解析配置，单独调用且缺省参数时才需要再读取环境。
    if k is None or threshold is None:
        config = RetrievalConfig.for_request(k, threshold)
        k = config.ORIGINAL_TOP_K
        threshold = config.RETRIEVAL_SIMILARITY_THRESHOLD
    if k <= 0:
        raise ValueError("召回数量 k 必须为正数。")
    if not -1 <= threshold <= 1:
        raise ValueError("召回相似度阈值必须在 [-1, 1] 范围内。")

    # 当前 Chroma 的带分向量查询是同步接口，返回值为余弦距离。
    hits = await asyncio.to_thread(
        vector_store.similarity_search_by_vector_with_relevance_scores,
        embedding=vector,
        k=k,
    )
    results = []
    for doc, distance in hits:
        similarity = 1.0 - float(distance)
        if similarity >= threshold:
            results.append((doc, similarity))
    return results
