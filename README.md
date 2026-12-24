# 头条新闻

面向移动端的新闻资讯应用。用户可以按分类浏览新闻，登录后管理收藏和浏览历史，还可以针对已发布的新闻提问，从回答下方的参考新闻跳转到原文。

[快速开始](#快速开始) · [新闻问答](#新闻问答) · [接口清单](#接口清单) · [项目结构](#项目结构) · [常见问题](#常见问题)

## 功能与技术栈

| 模块 | 功能 | 主要技术 |
| --- | --- | --- |
| [前端](news_frontend/) | 分类切换、分页浏览、新闻详情、个人中心、AI 问答 | Vue 3、Vite、Vant 4、Pinia、Vue Router、Axios |
| [后端](news_backend/) | 用户注册与登录、令牌鉴权、收藏和浏览历史、新闻查询与缓存 | FastAPI、SQLAlchemy、aiomysql、MySQL、Redis |
| [新闻检索与生成](news_rag/) | 新闻切片、向量检索、精排、根据原文生成带引用的回答 | LangChain、Chroma、BGE-M3、BGE Reranker、Qwen、DeepSeek |

前端统一请求 FastAPI。后端将 `news_rag` 作为本地 Python 包加载，开发时只需启动后端和前端两个服务。模型密钥由后端读取。

## 快速开始

以下命令使用 PowerShell 7。两个终端都从仓库根目录 `news/` 开始。

- 后端使用 Python 3.12 和 uv，数据库使用 MySQL 8.0，新闻分类和列表缓存使用 Redis 7。
- 前端使用 Node.js 20.19 至 20.x 或 22.12 及以上版本，并使用 npm 安装依赖。

### 1. 安装后端依赖

在终端一执行下列命令。已有的 `.env` 会保留。

```powershell
Set-Location news_backend
uv sync --locked
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item -LiteralPath .env.example -Destination .env
}
```

按本机环境编辑 `news_backend/.env`。完整参数见 [配置模板](news_backend/.env.example)。同名系统环境变量优先，修改配置后需重启后端。

| 配置项 | 用途 |
| --- | --- |
| `ASYNC_DATABASE_URL` | MySQL 连接地址，格式为 `mysql+aiomysql://用户名:密码@127.0.0.1:3306/news_app?charset=utf8mb4` |
| `REDIS_HOST`、`REDIS_PORT`、`REDIS_DB` | Redis 地址、端口和数据库编号，本地常用值为 `127.0.0.1`、`6379` 和 `0` |
| `DEEPSEEK_API_KEY` | 根据检索到的新闻生成回答时使用。只浏览新闻可留空 |
| `HYDE_ENABLED`、`QWEN_API_KEY` | 默认启用 HyDE，用 Qwen 生成辅助检索文本。只用原始问题检索时设为 `HYDE_ENABLED=false` |
| `SENTENCE_TRANSFORMERS_HOME` | 可选，指定本地向量模型和重排模型的缓存目录 |

### 2. 准备数据库

启动 MySQL 和 Redis。已有项目数据库和新闻数据时，确认连接地址后可直接进入下一步。

<details>
<summary>首次使用空数据库时，展开查看建表和示例新闻导入步骤</summary>

仓库未附带数据库转储文件。先在 MySQL 客户端创建与 `ASYNC_DATABASE_URL` 对应的数据库，并确保配置的账号有建表权限。

```sql
CREATE DATABASE IF NOT EXISTS news_app CHARACTER SET utf8mb4;
```

在终端一的 `news_backend/` 目录中执行以下命令。它根据 [ORM 模型](news_backend/models/) 创建缺少的表，并在分类表为空时插入一条演示新闻。已有表的结构不会自动迁移。

```powershell
@'
import asyncio
from sqlalchemy import select
from config.db_config import async_engine, AsyncSessionLocal
from models import favorite, history, users
from models.base import Base
from models.news import Category, News

async def initialize():
    try:
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with AsyncSessionLocal.begin() as db:
            if await db.scalar(select(Category.id).limit(1)) is None:
                category = Category(name="本地")
                db.add(category)
                await db.flush()
                db.add(News(
                    category_id=category.id,
                    title="演示新闻：市图书馆延长开放时间",
                    description="周末开放时间调整。",
                    content="市图书馆宣布，周六和周日的闭馆时间延长至晚上九点。",
                ))
    finally:
        await async_engine.dispose()

asyncio.run(initialize())
'@ | uv run --locked python -X utf8 -
```

</details>

### 3. 启动后端

在终端一的 `news_backend/` 目录执行以下命令。

```powershell
uv run --locked uvicorn main:app --reload
```

看到 `Application startup complete` 后即可访问 [Swagger 接口文档](http://127.0.0.1:8000/docs) 和 [ReDoc](http://127.0.0.1:8000/redoc)。新闻知识库在后台构建，看到“AI 问答已就绪”后即可提问。

### 4. 启动前端

在终端二执行以下命令。

```powershell
Set-Location news_frontend
npm ci
npm run dev
```

打开 [新闻首页](http://localhost:5173/)，可以在浏览器开发者工具中切换到移动设备视图。首次使用时通过 [注册页](http://localhost:5173/register) 创建账号。前端默认连接 `http://127.0.0.1:8000`，修改后端端口时请同步更新 [API 地址](news_frontend/src/config/api.js)。

## 新闻问答

登录后打开 [AI 问答](http://localhost:5173/aichat)。如果导入了上面的演示新闻，可以提问“市图书馆周末几点闭馆？”，然后点击回答下方的新闻标题核对原文。

1. 后端启动时在后台**构建知识库**，从 MySQL 读取已到发布时间、正文非空且有关联分类的新闻。每篇新闻作为父文档保留原文，切片经 BGE-M3 向量化后存入 Chroma。
2. 用户提问后，系统用原始问题**检索新闻**。启用 HyDE 后，Qwen 还会生成一段假设性回答辅助检索。合并去重后，重排模型选出最多 3 个切片，再根据切片找回新闻原文。
3. DeepSeek 根据问题和命中的新闻正文**生成回答**。前端按引用顺序显示新闻链接，未命中时提示没有找到相关新闻。

当前接口为单轮问答，每次只提交当前问题，一次返回完整 JSON。启用 HyDE 时问题会发送给 Qwen，生成回答时问题和命中的新闻正文会发送给 DeepSeek。请勿把模型密钥写入前端或提交到仓库。

### 请求示例

`POST /api/rag/AIchat` 要求登录。请求头使用 `Authorization: Bearer <token>`，令牌取自登录响应的 `data.token`。问题去除首尾空白后须为 1 至 500 个字符。

```json
{
  "question": "市图书馆周末几点闭馆？"
}
```

返回示例中的新闻 ID 以实际数据库为准。

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "answer": "市图书馆周六和周日均在晚上九点闭馆。[1]",
    "sources": [
      { "newsId": 1, "title": "演示新闻：市图书馆延长开放时间" }
    ]
  }
}
```

## 接口清单

以下路径相对于后端地址。需要登录的接口均通过 `Authorization` 请求头传递令牌。请求体和参数约束见 [Swagger](http://127.0.0.1:8000/docs)。

| 模块 | 方法 | 路径 | 用途 | 需登录 |
| --- | --- | --- | --- | --- |
| 新闻 | GET | `/api/news/categories` | 获取分类 | 否 |
| 新闻 | GET | `/api/news/list` | 按 `categoryId` 分类，使用 `page`、`pageSize` 分页 | 否 |
| 新闻 | GET | `/api/news/detail` | 按 `id` 获取详情及相关新闻 | 否 |
| 用户 | POST | `/api/user/register` | 注册 | 否 |
| 用户 | POST | `/api/user/login` | 登录并获取令牌 | 否 |
| 用户 | GET | `/api/user/info` | 获取个人信息 | 是 |
| 用户 | PUT | `/api/user/update` | 修改个人信息 | 是 |
| 用户 | PUT | `/api/user/password` | 修改密码 | 是 |
| 收藏 | GET | `/api/favorite/check` | 检查新闻收藏状态 | 是 |
| 收藏 | POST | `/api/favorite/add` | 收藏新闻 | 是 |
| 收藏 | DELETE | `/api/favorite/remove` | 取消收藏 | 是 |
| 收藏 | GET | `/api/favorite/list` | 分页获取收藏 | 是 |
| 收藏 | DELETE | `/api/favorite/clear` | 清空收藏 | 是 |
| 历史 | POST | `/api/history/add` | 添加浏览记录 | 是 |
| 历史 | GET | `/api/history/list` | 分页获取浏览记录 | 是 |
| 历史 | DELETE | `/api/history/delete/{history_id}` | 按浏览记录 ID 删除 | 是 |
| 历史 | DELETE | `/api/history/clear` | 清空浏览记录 | 是 |
| 问答 | POST | `/api/rag/AIchat` | 提交问题并获取回答与新闻来源 | 是 |

## 项目结构

```text
news/
├── news_backend/
│   ├── main.py                 # 应用入口、跨域设置和路由注册
│   ├── config/                 # 环境变量、MySQL 和 Redis 连接
│   ├── routers/                # HTTP 接口
│   ├── services/
│   │   ├── rag_init.py         # 后台构建知识库
│   │   └── rag_service.py      # 检索、精排、生成与来源整理
│   ├── models/                 # SQLAlchemy 数据表
│   ├── schemas/                # Pydantic 请求与响应模型
│   ├── crud/                   # 数据库查询和缓存读取
│   ├── cache/                  # 新闻缓存键和读写逻辑
│   ├── utils/                  # 鉴权、统一响应和异常处理
│   └── tests/                  # 配置与启动流程测试
├── news_frontend/src/
│   ├── config/api.js           # 后端地址
│   ├── views/                  # 新闻、登录、收藏、历史及问答页面
│   ├── components/             # 公共组件
│   ├── router/                 # 页面路由
│   └── store/                  # Pinia 状态管理
└── news_rag/src/rag_langchain/
    ├── loader/                 # 加载新闻和 Markdown
    ├── chunks/                 # 清洗与切片
    ├── storage/                # 父文档存储与子文档向量索引
    ├── config/                 # 问题改写、增强与检索参数
    ├── models/                 # 向量、重排和生成模型
    ├── query/                  # 问题处理与 HyDE 增强
    ├── retrieval/              # 双路召回与父文档回查
    ├── rerank/                 # 候选切片精排
    └── generation/             # 提示词与回答生成
```

## 常见问题

| 现象 | 处理方法 |
| --- | --- |
| 启动时报找不到 `main` 或 `routers` | 在 `news_backend/` 目录启动，或从仓库根目录执行 `uv run --directory news_backend --locked uvicorn main:app --reload` |
| 文档能打开，问答返回 503 | 如果提示正在初始化，等待后台构建完成。如果提示初始化失败，检查后端日志、数据库连接、已发布的新闻和模型缓存，修复后重启 |
| 首次加载或提问较慢 | 向量和重排模型默认在 CPU 上运行。首次使用可能需要下载模型，已有本地缓存时可配置 `SENTENCE_TRANSFORMERS_HOME` |
| 新增新闻后，问答仍找不到 | 当前索引保存在各进程内存中。重启后端可重建索引，开发时 `--reload` 触发的重启也会重新构建 |
| 问答返回 401 | 登录令牌无效或已过期，请重新登录 |
