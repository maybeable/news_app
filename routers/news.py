from fastapi import APIRouter

router = APIRouter(prefix="/api/news", tags=["news"])

@router.get("/getnews")
async def get_news():
    return {"message": "挂载成功"}