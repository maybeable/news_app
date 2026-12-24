import os
from functools import cache

from langchain_openai import ChatOpenAI

MODEL_NAME = "deepseek-flash"
BASE_URL = "https://api.deepseek.com"


@cache
def get_llm() -> ChatOpenAI:
    """首次生成回答时从进程环境读取密钥。"""
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if not api_key:
        raise ValueError("请设置环境变量 DEEPSEEK_API_KEY。")

    return ChatOpenAI(
        model=MODEL_NAME,
        base_url=BASE_URL,
        api_key=api_key,
        extra_body={"thinking": {"type": "disabled"}},
        timeout=60,
        max_retries=0,
    )
