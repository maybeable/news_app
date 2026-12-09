from fastapi import APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends, status
from config.db_config import get_database
from models.users import User
from schemas.users import UserRequest, UserAuthResponse, UserInfoResponse
from crud import users
from utils.response import success_response
from utils.auth import get_current_user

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

@router.post("/login")
async def login_user(user_data: UserRequest, db: AsyncSession = Depends(get_database)):
    user = await users.login_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = await users.create_token(db, user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功", data=response_data)

#查token查用户 - 封装crud + 功能整合成一个工具函数 - 路由通过依赖注入导入使用
@router.get("/info")
async def get_user_info(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_database)):
    
    return success_response(message="获取用户信息成功", data=UserInfoResponse.model_validate(user))