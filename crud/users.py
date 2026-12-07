from models.users import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from schemas.users import UserRequest
from utils import security

async def get_user_by_username(db: AsyncSession, user_data: UserRequest):
    stmt = select(User).where(User.username == user_data.username)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession, user_data: UserRequest):
    hashed_password = security.get_hash_password(user_data.password)
    user = User(username=user_data.username, password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user