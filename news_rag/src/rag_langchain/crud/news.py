from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from rag_langchain.db_models.news import (
    News,
    Category,
)


# 查询所有已发布的新闻
async def get_all_news(db: AsyncSession):

    stmt = (
        select(News, Category.name.label("category_name"),)
        .join(Category, News.category_id == Category.id,)
        .where(News.publish_time <= func.now(), func.trim(News.content) != "",)
        .order_by(News.id)
    )

    result = await db.execute(stmt)

    return result.all()