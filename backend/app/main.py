"""
Crawler Filter - 爬虫帖子 LLM 智能筛选系统
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import init_db, async_session
from app.api import filter, rules, settings
from app.services.llm import llm_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    await init_db()
    # 加载 LLM 端点
    async with async_session() as db:
        await llm_service.load_endpoints(db)
    print(f"✅ Crawler Filter 启动完成 | LLM 端点: {llm_service.endpoint_count}")
    yield
    print("👋 Crawler Filter 关闭")


app = FastAPI(
    title="Crawler Filter",
    description="爬虫帖子 LLM 智能筛选系统 - 语义级内容过滤，告别关键词误杀",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS - 允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(filter.router)
app.include_router(rules.router)
app.include_router(settings.router)


@app.get("/api/health", tags=["系统"])
async def health():
    return {
        "status": "ok",
        "llm_endpoints": llm_service.endpoint_count,
        "llm_available": llm_service.available_count,
    }
