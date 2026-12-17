from utils.cache import get_json_cache, set_cache
from typing import List, Dict, Any

CATEGORIES_KEY = "news:categories"

async def get_cached_categories():
    return await get_json_cache(CATEGORIES_KEY)

async def set_cached_categories(data: List[Dict[str, Any]], expire: int = 7200):
    return await set_cache(CATEGORIES_KEY, data, expire)
