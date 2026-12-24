import asyncio

from langchain_chroma import Chroma

from rag_langchain.query.processor import process_query
from rag_langchain.retrieval.hybrid_retrieve import hybrid_retrieve
from rag_langchain.rerank.reranker import rerank_documents
from rag_langchain.retrieval.parent_retrieve import retrieve_parent_documents
from rag_langchain.generation.answer import generate_answer


async def chat(
    question: str,
    vector_store: Chroma
):

    # 1. 原始问题向量化、HyDE 增强
    processed_query = await process_query(question)

    # 2. 双路向量召回
    retrieval = await hybrid_retrieve(
        vector_store,
        processed_query
    )

    # 3. 判断是否检索到相关新闻
    if not retrieval:
        return {
            "answer": "暂时没有找到与该问题相关的新闻。",
            "sources": []
        }

    # 4. 对召回的子文档进行精排
    children = await asyncio.to_thread(
        rerank_documents,
        question,
        retrieval
    )

    # 5. 根据子文档回查父文档
    parents = retrieve_parent_documents(children)

    # 6. 调用大模型生成回答
    answer = await asyncio.to_thread(
        generate_answer,
        question,
        parents
    )

    # 7. 提取引用新闻
    sources = [
        {
            "news_id": doc.metadata["news_id"],
            "title": doc.metadata["title"]
        }
        for doc in parents
    ]

    # 8. 返回问答结果
    return {
        "answer": answer,
        "sources": sources
    }