"""
设置 API - LLM 配置管理
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models.models import LLMConfig, Post, FilterResult, FilterRule
from app.models.schemas import LLMConfigCreate, LLMConfigUpdate, LLMConfigOut, StatsOut
from app.services.llm import llm_service

router = APIRouter(prefix="/api/settings", tags=["设置"])


def _mask_key(key: str) -> str:
    """脱敏 API Key"""
    if len(key) <= 8:
        return "****"
    return key[:4] + "****" + key[-4:]


# ========== LLM 配置 ==========

@router.get("/llm", response_model=list[LLMConfigOut], summary="获取 LLM 配置列表")
async def list_llm_configs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(LLMConfig).order_by(LLMConfig.priority.desc(), LLMConfig.id)
    )
    configs = result.scalars().all()
    out = []
    for c in configs:
        d = LLMConfigOut.model_validate(c)
        d.api_key = _mask_key(c.api_key)
        out.append(d)
    return out


@router.post("/llm", response_model=LLMConfigOut, summary="添加 LLM 配置")
async def create_llm_config(req: LLMConfigCreate, db: AsyncSession = Depends(get_db)):
    config = LLMConfig(**req.model_dump())
    db.add(config)
    await db.commit()
    await db.refresh(config)

    # 重新加载端点
    await llm_service.load_endpoints(db)

    out = LLMConfigOut.model_validate(config)
    out.api_key = _mask_key(config.api_key)
    return out


@router.put("/llm/{config_id}", response_model=LLMConfigOut, summary="更新 LLM 配置")
async def update_llm_config(config_id: int, req: LLMConfigUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMConfig).where(LLMConfig.id == config_id))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(404, "LLM 配置不存在")

    update_data = req.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(config, key, value)

    await db.commit()
    await db.refresh(config)
    await llm_service.load_endpoints(db)

    out = LLMConfigOut.model_validate(config)
    out.api_key = _mask_key(config.api_key)
    return out


@router.delete("/llm/{config_id}", summary="删除 LLM 配置")
async def delete_llm_config(config_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMConfig).where(LLMConfig.id == config_id))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(404, "LLM 配置不存在")

    await db.delete(config)
    await db.commit()
    await llm_service.load_endpoints(db)
    return {"message": "已删除"}


@router.post("/llm/{config_id}/toggle", summary="启用/禁用 LLM 配置")
async def toggle_llm_config(config_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMConfig).where(LLMConfig.id == config_id))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(404, "LLM 配置不存在")

    config.enabled = not config.enabled
    await db.commit()
    await llm_service.load_endpoints(db)
    return {"id": config.id, "enabled": config.enabled}


@router.post("/llm/reload", summary="重新加载 LLM 端点")
async def reload_llm(db: AsyncSession = Depends(get_db)):
    await llm_service.load_endpoints(db)
    return {
        "message": "已重新加载",
        "total_endpoints": llm_service.endpoint_count,
        "available_endpoints": llm_service.available_count,
    }


@router.post("/llm/test", summary="测试 LLM 连通性")
async def test_llm(config_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LLMConfig).where(LLMConfig.id == config_id))
    config = result.scalar_one_or_none()
    if not config:
        raise HTTPException(404, "LLM 配置不存在")

    from openai import AsyncOpenAI
    try:
        client = AsyncOpenAI(
            api_key=config.api_key,
            base_url=f"{config.api_base}/v1" if not config.api_base.endswith("/v1") else config.api_base,
            timeout=15,
        )
        resp = await client.chat.completions.create(
            model=config.model,
            messages=[{"role": "user", "content": "say hello"}],
            max_tokens=10,
        )
        return {"success": True, "model": config.model, "response": resp.choices[0].message.content}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ========== 统计 ==========

@router.get("/stats", response_model=StatsOut, summary="获取系统统计")
async def get_stats(db: AsyncSession = Depends(get_db)):
    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

    total_posts = (await db.execute(select(func.count(Post.id)))).scalar() or 0
    total_rules = (await db.execute(select(func.count(FilterRule.id)))).scalar() or 0
    total_results = (await db.execute(select(func.count(FilterResult.id)))).scalar() or 0
    passed_results = (await db.execute(
        select(func.count(FilterResult.id)).where(FilterResult.passed == True)
    )).scalar() or 0
    posts_today = (await db.execute(
        select(func.count(Post.id)).where(Post.submitted_at >= today)
    )).scalar() or 0
    llm_count = (await db.execute(select(func.count(LLMConfig.id)))).scalar() or 0

    pass_rate = (passed_results / total_results * 100) if total_results > 0 else 0

    return StatsOut(
        total_posts=total_posts,
        total_rules=total_rules,
        total_results=total_results,
        pass_rate=round(pass_rate, 1),
        posts_today=posts_today,
        llm_configs=llm_count,
    )
