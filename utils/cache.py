import json
from typing import Any
import redis.asyncio as redis
from config.cache_config import redis_client

async def get_cache(key: str):
    try:
         return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败{e}")

async def get_json_cache(key: str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data) #反序列化
        return None
    except Exception as e:
        print(f"获取json缓存失败{e}")
        return None

async def set_cache(key: str, value: Any, expire: int = 3600):
    try:
        if isinstance(value,(dict, list)):
            value = json.dumps(value, ensure_ascii=False) #中文正常保存
        await redis_client.setex(key, expire, value)
        return True
    except Exception as e:
        print(f"设置缓存失败：{e}")
        return False