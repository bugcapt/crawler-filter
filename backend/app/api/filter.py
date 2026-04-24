"""
筛选 API - 爬虫提交帖子，返回筛选结果
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import get_db
from app.models.models import Post, FilterRule
from app.models.schemas import (
    PostSubmit, FilterRequest, FilterResponse, FilterResultOut,
    BatchFilterRequest, BatchFilterResponse,
)
from app.services.filter import filter_post_with_rules

router = APIRouter(prefix="/api/filter", tags=["筛选"])


@router.post("/check", response_model=FilterResponse, summary="单条帖子筛选")
async def check_post(req: FilterRequest, db: AsyncSession = Depends(get_db)):
    """
    爬虫提交一条帖子，系统用 LLM + 规则进行筛选
    返回是否通过及各规则的详细结果
    """
    # 保存帖子
    post = Post(
        source=req.post.source,
        title=req.post.title,
        content=req.post.content,
        url=req.post.url,
        author=req.post.author,
        extra=req.post.extra or {},
    )
    db.add(post)
    await db.flush()

    # 筛选
    all_passed, results = await filter_post_with_rules(db, post, req.rule_ids)

    # 保存结果
    for r in results:
        db.add(r)
    await db.commit()

    passed_count = sum(1 for r in results if r.passed)

    return FilterResponse(
        post_id=post.id,
        passed=all_passed,
        results=[
            FilterResultOut(
                id=r.id,
                post_id=r.post_id,
                rule_id=r.rule_id,
                passed=r.passed,
                confidence=r.confidence,
                reason=r.reason,
                llm_model=r.llm_model,
                llm_latency_ms=r.llm_latency_ms,
                created_at=r.created_at,
            )
            for r in results
        ],
        total_rules=len(results),
        passed_rules=passed_count,
    )


@router.post("/batch", response_model=BatchFilterResponse, summary="批量帖子筛选")
async def batch_check(req: BatchFilterRequest, db: AsyncSession = Depends(get_db)):
    """批量提交帖子进行筛选"""
    if len(req.posts) > 100:
        raise HTTPException(400, "单次最多 100 条帖子")

    batch_results = []
    total_passed = 0

    for post_data in req.posts:
        post = Post(
            source=post_data.source,
            title=post_data.title,
            content=post_data.content,
            url=post_data.url,
            author=post_data.author,
            extra=post_data.extra or {},
        )
        db.add(post)
        await db.flush()

        all_passed, results = await filter_post_with_rules(db, post, req.rule_ids)
        for r in results:
            db.add(r)

        if all_passed:
            total_passed += 1

        batch_results.append(FilterResponse(
            post_id=post.id,
            passed=all_passed,
            results=[
                FilterResultOut(
                    id=r.id,
                    post_id=r.post_id,
                    rule_id=r.rule_id,
                    passed=r.passed,
                    confidence=r.confidence,
                    reason=r.reason,
                    llm_model=r.llm_model,
                    llm_latency_ms=r.llm_latency_ms,
                    created_at=r.created_at,
                )
                for r in results
            ],
            total_rules=len(results),
            passed_rules=sum(1 for r in results if r.passed),
        ))

    await db.commit()

    return BatchFilterResponse(
        total=len(req.posts),
        passed=total_passed,
        rejected=len(req.posts) - total_passed,
        results=batch_results,
    )


@router.get("/history", summary="筛选历史")
async def get_history(
    page: int = 1,
    size: int = 20,
    source: str = None,
    passed: bool = None,
    db: AsyncSession = Depends(get_db),
):
    """查看筛选历史记录"""
    query = select(Post).options(selectinload(Post.results))

    if source:
        query = query.where(Post.source == source)
    if passed is not None:
        # 需要关联 FilterResult
        pass

    query = query.order_by(Post.submitted_at.desc())
    query = query.offset((page - 1) * size).limit(size)

    result = await db.execute(query)
    posts = result.scalars().unique().all()

    return {
        "total": len(posts),
        "page": page,
        "size": size,
        "items": [
            {
                "id": p.id,
                "source": p.source,
                "title": p.title,
                "content": p.content[:200],
                "url": p.url,
                "author": p.author,
                "submitted_at": p.submitted_at.isoformat(),
                "results": [
                    {
                        "rule_id": r.rule_id,
                        "passed": r.passed,
                        "confidence": r.confidence,
                        "reason": r.reason,
                    }
                    for r in p.results
                ],
            }
            for p in posts
        ],
    }
