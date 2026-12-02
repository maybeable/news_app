from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update
from models.news import Category, News

async def get_categories(db: AsyncSession, skip: int=0, limit: int=100):
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_news_list(db: AsyncSession, category_id: int, skip: int=0, limit: int=10):
    #查询指定分类的新闻列表
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return  result.scalars().all()

async def get_news_count(db: AsyncSession, category_id: int):
    #查询指定分类的新闻总数
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()

async def get_news_detail(db: AsyncSession, news_id: int):
    #查询指定新闻的详细信息
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def increment_news_views(db: AsyncSession, news_id: int):
    #增加新闻浏览量
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0  # 返回受影响的行数，表示浏览量是否增加成功

async def get_news_related(db: AsyncSession, news_id: int, category_id: int):
    #查询指定新闻的相关信息
    stmt = (select(News).where(News.category_id == category_id, News.id != news_id).order_by(News.created_at.desc()).limit(5))
    result = await db.execute(stmt)
    return result.scalars().all()