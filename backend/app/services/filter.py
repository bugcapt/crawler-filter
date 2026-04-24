"""
筛选引擎 - 用 LLM 对帖子进行语义筛选
"""
import json
import re
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import FilterRule, Post, FilterResult
from app.services.llm import llm_service


SYSTEM_PROMPT = """你是一个内容筛选助手。根据用户定义的规则，判断帖子是否符合要求。

你必须严格返回 JSON 格式：
{
    "passed": true/false,
    "confidence": 0.0-1.0,
    "reason": "简短理由"
}

只返回 JSON，不要返回任何其他内容。"""


async def filter_post(
    db: AsyncSession,
    post: Post,
    rule: FilterRule,
) -> FilterResult:
    """用单条规则筛选一个帖子"""

    # 构造提示词
    prompt = rule.prompt_template.replace("{content}", post.content)
    if post.title:
        prompt = prompt.replace("{title}", post.title)
    if post.url:
        prompt = prompt.replace("{url}", post.url)
    if post.author:
        prompt = prompt.replace("{author}", post.author)

    # 调用 LLM
    try:
        result = await llm_service.chat(prompt, system=SYSTEM_PROMPT, temperature=0.1)
        llm_output = result["content"]
        model_used = result["model"]
        latency = result["latency_ms"]
    except Exception as e:
        # LLM 调用失败，默认通过（不阻塞）
        return FilterResult(
            post_id=post.id,
            rule_id=rule.id,
            passed=True,
            confidence=0.0,
            reason=f"LLM 调用失败: {str(e)}",
            llm_model="",
            llm_latency_ms=0,
        )

    # 解析 LLM 输出
    passed, confidence, reason = _parse_llm_output(llm_output, rule)

    return FilterResult(
        post_id=post.id,
        rule_id=rule.id,
        passed=passed,
        confidence=confidence,
        reason=reason,
        llm_model=model_used,
        llm_latency_ms=latency,
    )


async def filter_post_with_rules(
    db: AsyncSession,
    post: Post,
    rule_ids: list[int] | None = None,
) -> tuple[bool, list[FilterResult]]:
    """
    用所有启用规则筛选一个帖子
    返回: (是否通过全部规则, 各规则结果列表)
    """
    query = select(FilterRule).where(FilterRule.enabled == True)
    if rule_ids:
        query = query.where(FilterRule.id.in_(rule_ids))
    query = query.order_by(FilterRule.priority.desc())

    result = await db.execute(query)
    rules = result.scalars().all()

    if not rules:
        # 没有规则，默认通过
        return True, []

    results = []
    all_passed = True

    for rule in rules:
        fr = await filter_post(db, post, rule)
        results.append(fr)
        if not fr.passed:
            all_passed = False

    return all_passed, results


def _parse_llm_output(output: str, rule: FilterRule) -> tuple[bool, float, str]:
    """解析 LLM 返回的 JSON"""
    try:
        # 尝试提取 JSON
        json_match = re.search(r'\{[^}]+\}', output, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
        else:
            data = json.loads(output)

        passed = bool(data.get("passed", False))
        confidence = float(data.get("confidence", 0.5))
        reason = str(data.get("reason", ""))

        # 应用阈值
        if passed and confidence < rule.threshold:
            passed = False
            reason = f"[置信度 {confidence:.2f} < 阈值 {rule.threshold}] {reason}"

        return passed, confidence, reason

    except (json.JSONDecodeError, ValueError):
        # JSON 解析失败，尝试从文本推断
        passed = any(kw in output.lower() for kw in ["true", "通过", "pass", "符合"])
        return passed, 0.3, f"JSON 解析失败，文本推断: {output[:200]}"
