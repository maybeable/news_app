from datetime import datetime, timedelta
import uuid
from models.users import User, UserToken
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from schemas.users import UserRequest, UserUpdateRequest
from utils import security
from fastapi import HTTPException

async def get_user_by_username(db: AsyncSession, username: str):
    stmt = select(User).where(User.username == username)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession, user_data: UserRequest):
    hashed_password = security.get_hash_password(user_data.password)
    user = User(username=user_data.username, password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def create_token(db: AsyncSession, user_id: int):
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)
    query = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(query)
    user_token = result.scalar_one_or_none()

    if user_token:
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db.add(user_token)
        await db.commit()
        
    return token

async def login_user(db: AsyncSession, username: str, password: str):
    user = await get_user_by_username(db, username)
    if not user:
        return None
    if not security.verify_password(password, user.password):
        return None
    
    return user

async def get_user_token(db: AsyncSession, token: str):
    query_1 = select(UserToken).where(UserToken.token == token)
    result = await db.execute(query_1)
    db_token = result.scalar_one_or_none()

    if not db_token or db_token.expires_at <= datetime.now():
        return None

    query_2 = select(User).where(User.id == db_token.user_id)
    result = await db.execute(query_2)
    return result.scalar_one_or_none()

async def update_user_info(db: AsyncSession, username: str, user_info: UserUpdateRequest):
    query = update(User).where(User.username == username).values(**user_info.model_dump(exclude_unset=True, exclude_none=True))
    result = await db.execute(query)
    await db.commit()

    if result.rowcount == 0:
        return HTTPException(status_code=404, detail="用户不存在")
    updated_userinfo = await get_user_by_username(db, username)
    return updated_userinfo


async def change_user_password(db: AsyncSession, user: User, username: str, old_password: str, new_password: str):
    if not security.verify_password(old_password, user.password):
        return False

    hashed_new_password = security.get_hash_password(new_password)
    user.password = hashed_new_password
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return True
            