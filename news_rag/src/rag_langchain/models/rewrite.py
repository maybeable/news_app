from functools import cache

from langchain_openai import ChatOpenAI

from rag_langchain.config.query_config import RewriteConfig

MODEL_NAME = "qwen-flash"


# 首次调用时初始化百炼 Query 改写模型，后续复用同一实例
@cache
def get_rewrite_llm() -> ChatOpenAI:
    config = RewriteConfig()
    api_key = config.QWEN_API_KEY.get_secret_value().strip()
    if not api_key:
        raise ValueError("请设置环境变量 QWEN_API_KEY。")

    return ChatOpenAI(
        model=MODEL_NAME,
        base_url=config.QWEN_BASE_URL,
        api_key=api_key,
        temperature=config.REWRITE_TEMPERATURE,
        extra_body={
            "enable_thinking": False,
            # 百炼 qwen-flash 使用 max_tokens，避免 LangChain 将其改名。
            "max_tokens": config.REWRITE_MAX_TOKENS,
        },
        timeout=config.REWRITE_TIMEOUT,
        max_retries=0,
    )
