from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import config.conf  # noqa: F401  在路由和模型导入前加载后端环境变量
from routers import news, users, favorite, history
from utils.exception_handlers import register_exception_handlers

app = FastAPI()

register_exception_handlers(app)  # 注册全局异常处理器

origins = [
    "http://localhost",
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True, #cookie
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "这是一个新闻网站的后端接口"}

app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)
