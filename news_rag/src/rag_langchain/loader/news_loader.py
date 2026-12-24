from langchain_core.documents import Document
from sqlalchemy.ext.asyncio import AsyncSession

from rag_langchain.crud.news import get_all_news


async def load_news(
    db: AsyncSession
) -> list[Document]:

    # 1. 查询新闻
    rows = await get_all_news(db)

    documents = []

    # 2. 遍历新闻及其分类
    for news, category_name in rows:

        # 3. 创建父文档
        document = Document(
            page_content=news.content.strip(),
            metadata={
                "source_type": "news",
                "parent_id": f"news:{news.id}",
                "news_id": news.id,
                "title": news.title,
                "description": news.description or "",
                "category_id": news.category_id,
                "category_name": category_name,
                "publish_time": news.publish_time.isoformat(),
            }
        )

        documents.append(document)

    return documents
