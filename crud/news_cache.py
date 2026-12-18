from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update
from models.news import Category, News
from cache.news_cache import get_cached_categories, set_cached_categories, set_cached_list, get_cached_list
from fastapi.encoders import jsonable_encoder

async def get_categories(db: AsyncSession, skip: int=0, limit: int=100):
    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories
    
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()

    if categories:
        categories = jsonable_encoder(categories)
        await set_cached_categories(categories)

    return categories


async def get_news_list(db: AsyncSession, category_id: int, skip: int=0, limit: int=10):
    page = skip // limit + 1
    cached_news_list = await get_cached_list(category_id, page, limit)
    if cached_news_list is not None:
        return cached_news_list
    #查询指定分类的新闻列表
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list = result.scalars().all()

    if news_list is not None:
        news_list = jsonable_encoder(news_list)
        await set_cached_list(category_id, page, limit, news_list)

    return news_list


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

async def get_news_related(db: AsyncSession, news_id: int, category_id: int, limit: int=5):
    #查询指定新闻的相关信息
    stmt = (select(News).where(
        News.category_id == category_id, 
        News.id != news_id
    ).order_by(
        News.views.desc(),
        News.publish_time.desc()
    ).limit(limit))
    result = await db.execute(stmt)
    related_news = result.scalars().all()
    return [{"id": news.id,
            "title": news.title,
            "description": news.description,
            "content": news.content,
            "image": news.image,
            "author": news.author,
            "publish_time": news.publish_time,
            "views": news.views
    } for news in related_news]