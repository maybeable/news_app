import asyncio
import logging
from contextlib import asynccontextmanager, suppress
from typing import TYPE_CHECKING

from fastapi import FastAPI
from langchain_core.documents import Document

from config.db_config import AsyncSessionLocal
from rag_langchain.loader.news_loader import load_news

if TYPE_CHECKING:
    from langchain_chroma import Chroma

logger = logging.getLogger("uvicorn.error")


def _build_index(documents: list[Document]) -> "Chroma":
    # 在工作线程中加载模型依赖、切片和向量化，避免阻塞其他接口。
    from rag_langchain.chunks.splitter import split_news
    from rag_langchain.storage.child_store import save_child_documents
    from rag_langchain.storage.parent_store import save_parent_documents
    from services import rag_service  # noqa: F401  预加载问答依赖，避免首次提问阻塞事件循环

    parents, children = split_news(documents)
    logger.info("新闻知识库共 %d 篇新闻，%d 个切片", len(parents), len(children))
    if not children:
        raise RuntimeError("没有可用于构建知识库的新闻")

    vector_store = save_child_documents(children)
    save_parent_documents(parents)
    return vector_store


async def init_rag() -> "Chroma":
    async with AsyncSessionLocal() as db:
        documents = await load_news(db)
    return await asyncio.to_thread(_build_index, documents)


async def _initialize(app: FastAPI) -> None:
    logger.info("正在后台初始化新闻知识库")
    try:
        app.state.vector_store = await init_rag()
    except Exception:
        app.state.rag_init_failed = True
        logger.exception("新闻知识库初始化失败，其他接口仍可使用")
    else:
        logger.info("新闻知识库初始化完成，AI 问答已就绪")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.vector_store = None
    app.state.rag_init_failed = False
    task = asyncio.create_task(_initialize(app), name="init_rag")
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        app.state.vector_store = None
