from datetime import datetime
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


async def get_history_record(db: AsyncSession, user_id: int, news_id: int) -> Optional[History]:
    # 查询指定用户对指定新闻的浏览记录，取最近一条
    stmt = (
        select(History)
        .where(
            History.user_id == user_id,
            History.news_id == news_id
        )
        .order_by(History.view_time.desc())
        .limit(1)
    )
    result = await db.execute(stmt)
    return result.scalars().first()


async def add_history(db: AsyncSession, user_id: int, news_id: int):
    # 新增浏览记录
    history = History(user_id=user_id, news_id=news_id)
    db.add(history)
    await db.commit()
    await db.refresh(history)
    return history


async def update_history_time(db: AsyncSession, history: History) -> History:
    # 重复浏览时只更新原记录的浏览时间，不新增记录
    history.view_time = datetime.now()
    await db.commit()
    await db.refresh(history)
    return history


async def add_or_update_history(db: AsyncSession, user_id: int, news_id: int) -> History:
    # 同一用户重复浏览同一新闻：更新浏览时间；否则新增记录
    history = await get_history_record(db, user_id, news_id)
    if history:
        return await update_history_time(db, history)
    add_news_history = await add_history(db, user_id, news_id)
    return add_news_history


async def get_history_list(db: AsyncSession, user_id: int, page: int = 1, page_size: int = 10):
    # 统计当前用户的浏览记录总数
    count_stmt = select(func.count(History.id)).where(History.user_id == user_id)
    count_result = await db.execute(count_stmt)
    total = count_result.scalar_one()

    # 查询当前用户的浏览历史（关联新闻表取标题和封面），按浏览时间倒序
    offset = (page - 1) * page_size
    stmt = (
    select(
        News.id, News.title, News.image, News.author, News.publish_time,
        History.view_time, History.id
    )
    .join(News, News.id == History.news_id)
    .where(History.user_id == user_id)
    .order_by(History.view_time.desc(), History.id.desc())
    .offset(offset)
    .limit(page_size)
)
    result = await db.execute(stmt)
    rows = result.all()
    return rows, total

