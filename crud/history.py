from datetime import datetime

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


async def get_history(db: AsyncSession, user_id: int, news_id: int):
    # 查询指定用户对指定新闻的浏览记录
    stmt = select(History).where(
        History.user_id == user_id,
        History.news_id == news_id
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def add_history(db: AsyncSession, user_id: int, news_id: int):
    """
    新增浏览记录。
    (user_id, news_id) 有唯一索引：同一用户对同一新闻只保留一条，
    重复浏览时只刷新浏览时间，避免触发唯一索引冲突。
    """
    history = await get_history(db, user_id, news_id)

    if history:
        history.view_time = datetime.now()
    else:
        history = History(user_id=user_id, news_id=news_id)
        db.add(history)

    await db.commit()
    await db.refresh(history)
    return history


async def get_history_list(db: AsyncSession, user_id: int, page: int = 1, page_size: int = 10):
    """查询指定用户的浏览历史列表（关联新闻表），按浏览时间倒序分页"""

    count_stmt = select(func.count(History.id)).where(History.user_id == user_id)
    count_result = await db.execute(count_stmt)
    total = count_result.scalar_one()

    offset = (page - 1) * page_size
    stmt = (
        select(News, History.view_time.label("view_time"), History.id.label("history_id"))
        .join(History, History.news_id == News.id)
        .where(History.user_id == user_id)
        .order_by(History.view_time.desc())
        .offset(offset)
        .limit(page_size)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return rows, total


async def delete_history(db: AsyncSession, user_id: int, history_id: int):
    """
    删除指定用户的单条浏览记录，返回是否删除成功。
    必须带上 user_id 条件，避免越权删除别人的记录。
    """
    stmt = delete(History).where(
        History.id == history_id,
        History.user_id == user_id
    )
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0


async def clear_history(db: AsyncSession, user_id: int):
    """
    清空指定用户的全部浏览记录，返回删除的记录数。
    只按 user_id 过滤，避免误删其他用户的历史记录。
    """
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return max(result.rowcount or 0, 0)
