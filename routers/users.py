from fastapi import APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from config.db_config import get_database
from schemas.users import UserRequest, UserAuthResponse, UserInfoResponse
from crud import users
from utils.response import success_response

router = APIRouter(prefix="/api/user", tags=["users"])

@router.post("/register")
async def register_user(user_data: UserRequest, db: AsyncSession = Depends(get_database)):
    existing_user = await users.get_user_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="用户名已存在")
    new_user = await users.create_user(db, user_data)
    user_token = await users.create_token(db, new_user.id)
    response_data = UserAuthResponse(token=user_token, user_info=UserInfoResponse.model_validate(new_user))
    return success_response(message="注册成功", data=response_data)