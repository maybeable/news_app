from utils.cache import get_json_cache, set_cache
from typing import List, Dict, Any

CATEGORIES_KEY = "news:categories"
CATEGORIES_EXPIRE = 7200
NEWS_LIST_KEY = "news_list:"
NEWS_LIST_EXPIRE = 1800

async def get_cached_categories():
    return await get_json_cache(CATEGORIES_KEY)

async def set_cached_categories(data: List[Dict[str, Any]], expire: int = CATEGORIES_EXPIRE):
    return await set_cache(CATEGORIES_KEY, data, expire)

async def get_cached_list(
        category_id: int | None, 
        page: int, 
        page_size: int, 
):
    category_part =  category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_KEY}:{category_part}:{page}:{page_size}"
    return await get_json_cache(key)


async def set_cached_list(
        category_id: int | None, 
        page: int, 
        page_size: int, 
        news_list: List[Dict[str, Any]],
        expire: int = NEWS_LIST_EXPIRE
):
    category_part =  category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_KEY}:{category_part}:{page}:{page_size}"
    return await set_cache(key, news_list, expire)

