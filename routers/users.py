from fastapi import APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from config.db_config import get_database
from schemas.users import UserRequest
from crud import users

router = APIRouter(prefix="/api/user", tags=["users"])

@router.post("/register")
async def register_user(user_data: UserRequest, db: AsyncSession = Depends(get_database)):
    existing_user = await users.get_user_by_username(db, user_data)
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    new_user = await users.create_user(db, user_data)

    return {
        "code": 200,
        "message": "注册成功",
        "data": {
            "token": "访问令牌",
            "userInfo": {
                "id": new_user.id,
                "username": new_user.username,
                "bio": new_user.bio,
                "avatar": new_user.avatar
            }
        }
    }
