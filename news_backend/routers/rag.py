from models.users import User
from utils.auth import get_current_user
from fastapi import APIRouter, HTTPException, Depends, Request
from schemas.rag import RagChatRequest, RagChatResponse
from utils.response import success_response

router = APIRouter(prefix="/api/rag", tags=["rag"])

@router.post("/AIchat")
async def chat(
    chat_data: RagChatRequest,
    request: Request,
    user: User = Depends(get_current_user)
):
    # 获取向量数据库
    vector_store = getattr(request.app.state, "vector_store", None)

    if vector_store is None:
        if getattr(request.app.state, "rag_init_failed", False):
            raise HTTPException(status_code=503, detail="新闻知识库初始化失败，问答暂时不可用")
        raise HTTPException(status_code=503, detail="新闻知识库正在初始化，请稍后再试")

    # 后台任务已加载问答依赖，注册路由时无需等待模型库导入。
    from services import rag_service

    result = await rag_service.chat(
        question=chat_data.question,
        vector_store=vector_store
    )

    return success_response(message="success", data=RagChatResponse.model_validate(result))
