"""
LLM 服务 - 多 API Key 轮询 + 自动降级
支持 OpenAI 兼容接口（OpenAI / DeepSeek / 通义千问 / 本地 Ollama 等）
"""
import time
import random
import asyncio
from dataclasses import dataclass, field
from typing import Optional
from openai import AsyncOpenAI
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import LLMConfig


@dataclass
class LLMEndpoint:
    """一个可用的 LLM 端点"""
    id: int
    name: str
    api_base: str
    api_key: str
    model: str
    priority: int
    max_rpm: int
    failures: int = 0
    last_failure: float = 0
    disabled: bool = False


class LLMService:
    """LLM 调用服务，支持多 Key 轮询和自动降级"""

    def __init__(self):
        self._endpoints: list[LLMEndpoint] = []
        self._lock = asyncio.Lock()

    async def load_endpoints(self, db: AsyncSession):
        """从数据库加载启用的 LLM 配置"""
        result = await db.execute(
            select(LLMConfig)
            .where(LLMConfig.enabled == True)
            .order_by(LLMConfig.priority.desc())
        )
        configs = result.scalars().all()

        async with self._lock:
            self._endpoints = [
                LLMEndpoint(
                    id=c.id,
                    name=c.name,
                    api_base=c.api_base.rstrip("/"),
                    api_key=c.api_key,
                    model=c.model,
                    priority=c.priority,
                    max_rpm=c.max_rpm,
                )
                for c in configs
            ]

    def _get_available_endpoints(self) -> list[LLMEndpoint]:
        """获取可用端点，按优先级排序，失败的降级"""
        now = time.time()
        available = []
        for ep in self._endpoints:
            # 失败超过 5 次且 5 分钟内，跳过
            if ep.failures >= 5 and (now - ep.last_failure) < 300:
                continue
            available.append(ep)

        if not available:
            # 全部不可用时重置失败计数
            for ep in self._endpoints:
                ep.failures = 0
            available = list(self._endpoints)

        # 按优先级排序，同优先级随机
        available.sort(key=lambda e: (-e.priority, random.random()))
        return available

    async def chat(self, prompt: str, system: str = "", temperature: float = 0.3) -> dict:
        """
        调用 LLM，自动轮询多个端点
        返回: {"content": str, "model": str, "latency_ms": int, "endpoint": str}
        """
        endpoints = self._get_available_endpoints()
        if not endpoints:
            raise RuntimeError("没有可用的 LLM 端点，请在设置中添加 API 配置")

        last_error = None
        for ep in endpoints:
            try:
                client = AsyncOpenAI(
                    api_key=ep.api_key,
                    base_url=f"{ep.api_base}/v1" if not ep.api_base.endswith("/v1") else ep.api_base,
                    timeout=30,
                )
                start = time.time()
                messages = []
                if system:
                    messages.append({"role": "system", "content": system})
                messages.append({"role": "user", "content": prompt})

                response = await client.chat.completions.create(
                    model=ep.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=1000,
                )
                latency = int((time.time() - start) * 1000)

                # 成功，重置失败计数
                ep.failures = 0

                return {
                    "content": response.choices[0].message.content.strip(),
                    "model": ep.model,
                    "latency_ms": latency,
                    "endpoint": ep.name,
                }
            except Exception as e:
                ep.failures += 1
                ep.last_failure = time.time()
                last_error = e
                continue

        raise RuntimeError(f"所有 LLM 端点均调用失败，最后错误: {last_error}")

    @property
    def endpoint_count(self) -> int:
        return len(self._endpoints)

    @property
    def available_count(self) -> int:
        return len(self._get_available_endpoints())


# 全局单例
llm_service = LLMService()
