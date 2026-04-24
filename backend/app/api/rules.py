"""
规则管理 API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models.models import FilterRule
from app.models.schemas import RuleCreate, RuleUpdate, RuleOut

router = APIRouter(prefix="/api/rules", tags=["规则"])


@router.get("/", response_model=list[RuleOut], summary="获取所有规则")
async def list_rules(enabled_only: bool = False, db: AsyncSession = Depends(get_db)):
    query = select(FilterRule).order_by(FilterRule.priority.desc(), FilterRule.id.desc())
    if enabled_only:
        query = query.where(FilterRule.enabled == True)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{rule_id}", response_model=RuleOut, summary="获取单条规则")
async def get_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FilterRule).where(FilterRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(404, "规则不存在")
    return rule


@router.post("/", response_model=RuleOut, summary="创建规则")
async def create_rule(req: RuleCreate, db: AsyncSession = Depends(get_db)):
    rule = FilterRule(**req.model_dump())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.put("/{rule_id}", response_model=RuleOut, summary="更新规则")
async def update_rule(rule_id: int, req: RuleUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FilterRule).where(FilterRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(404, "规则不存在")

    update_data = req.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(rule, key, value)

    await db.commit()
    await db.refresh(rule)
    return rule


@router.delete("/{rule_id}", summary="删除规则")
async def delete_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FilterRule).where(FilterRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(404, "规则不存在")

    await db.delete(rule)
    await db.commit()
    return {"message": "已删除"}


@router.post("/{rule_id}/toggle", summary="启用/禁用规则")
async def toggle_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FilterRule).where(FilterRule.id == rule_id))
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(404, "规则不存在")

    rule.enabled = not rule.enabled
    await db.commit()
    return {"id": rule.id, "enabled": rule.enabled}
