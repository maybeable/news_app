from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent

# 后端和 RAG 共用进程环境，部署时提供的变量优先。
load_dotenv(BASE_DIR / ".env", override=False)


class Settings(BaseSettings):
    ASYNC_DATABASE_URL: str
    SQL_ECHO: bool = False

    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_DB: int


settings = Settings()
