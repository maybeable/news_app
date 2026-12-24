import asyncio

from rag_langchain.models.rewrite import get_rewrite_llm
from rag_langchain.query.prompt import HYDE_PROMPT


async def generate_hyde(query: str) -> str:
    """生成供检索使用的假设性新闻正文，不作为回答依据。"""
    model = await asyncio.to_thread(get_rewrite_llm)
    messages = HYDE_PROMPT.format_messages(query=query)
    response = await model.ainvoke(messages)
    if response.response_metadata.get("finish_reason") == "length":
        return ""
    return response.text.strip()
