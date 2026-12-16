from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # 这里的变量名必须和 .env 文件里的一模一样
    ASYNC_DATABASE_URL: str
    SQL_ECHO: bool = False

    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_DB: int
    # 告诉 Pydantic 去读取 .env 文件
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

# 实例化一个全局配置对象
settings = Settings()