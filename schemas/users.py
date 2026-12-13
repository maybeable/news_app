from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class UserRequest(BaseModel):
    username: str
    password: str


class UserInfoBase(BaseModel):

    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    
class UserInfoResponse(UserInfoBase):
    id: int
    username: str

    model_config = ConfigDict(
        from_attributes=True #允许从ORM模型对象中创建Pydantic模型实例
    )

    

class UserAuthResponse(BaseModel):
    token: str
    user_info: UserInfoResponse = Field(..., alias="userInfo")

    model_config = ConfigDict(
        populate_by_name=True,   #允许使用别名字段名进行数据填充
        from_attributes=True
    )

class UserUpdateRequest(BaseModel):
    nickname :str = None
    avatar :str = None
    gender :str = None
    bio :str = None
    phone :str = None

class UserChangepwdRequest(BaseModel):
    old_password: str = Field(..., alias="oldPassword", description="旧密码")
    new_password: str = Field(..., min_length=8, max_length=12, alias="newPassword", description="新密码")
