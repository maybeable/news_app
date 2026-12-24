from fastapi import Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_config import news_get_database
from crud.users import get_user_token

async def get_current_user(
        authorization: str = Header(..., alias="Authorization"), 
        db: AsyncSession = Depends(news_get_database)
):
    
    token = authorization.replace("Bearer ", "")
    user = await get_user_token(db, token)

    if not user:
        raise HTTPException(status_code=401, detail="无效的令牌或令牌已过期")

    return user