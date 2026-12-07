from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # 这里的变量名必须和 .env 文件里的一模一样
    ASYNC_DATABASE_URL: str
    SQL_ECHO: bool = False
    # 告诉 Pydantic 去读取 .env 文件
    model_config = {
        "env_file": ".env",
        "extra": "ignore" # 忽略 .env 中多出来的其他变量
    }

# 实例化一个全局配置对象
settings = Settings()