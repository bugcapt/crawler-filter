from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


# ========== FilterRule ==========
class RuleCreate(BaseModel):
    name: str = Field(..., max_length=100, description="规则名称")
    description: str = Field("", description="规则描述")
    prompt_template: str = Field(..., description="LLM 提示词模板，用 {content} 占位")
    pass_label: str = Field("PASS", description="通过标签")
    reject_label: str = Field("REJECT", description="拒绝标签")
    threshold: float = Field(0.7, ge=0, le=1, description="置信度阈值")
    enabled: bool = Field(True, description="是否启用")
    priority: int = Field(0, description="优先级")


class RuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    prompt_template: Optional[str] = None
    pass_label: Optional[str] = None
    reject_label: Optional[str] = None
    threshold: Optional[float] = None
    enabled: Optional[bool] = None
    priority: Optional[int] = None


class RuleOut(BaseModel):
    id: int
    name: str
    description: str
    prompt_template: str
    pass_label: str
    reject_label: str
    threshold: float
    enabled: bool
    priority: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ========== Post ==========
class PostSubmit(BaseModel):
    source: str = Field("unknown", description="爬虫来源标识")
    title: str = Field("", description="帖子标题")
    content: str = Field(..., description="帖子内容")
    url: str = Field("", description="原文链接")
    author: str = Field("", description="作者")
    extra: dict[str, Any] = Field(default_factory=dict, description="扩展字段")


class PostOut(BaseModel):
    id: int
    source: str
    title: str
    content: str
    url: str
    author: str
    extra: dict
    submitted_at: datetime
    results: list["FilterResultOut"] = []

    class Config:
        from_attributes = True


# ========== FilterResult ==========
class FilterResultOut(BaseModel):
    id: int
    post_id: int
    rule_id: int
    passed: bool
    confidence: float
    reason: str
    llm_model: str
    llm_latency_ms: int
    created_at: datetime
    rule_name: Optional[str] = None

    class Config:
        from_attributes = True


# ========== LLMConfig ==========
class LLMConfigCreate(BaseModel):
    name: str = Field(..., max_length=100)
    api_base: str = Field(..., description="API 地址")
    api_key: str = Field(..., description="API Key")
    model: str = Field(..., description="模型名称")
    enabled: bool = Field(True)
    priority: int = Field(0, description="优先级，越大越先使用")
    max_rpm: int = Field(60)


class LLMConfigUpdate(BaseModel):
    name: Optional[str] = None
    api_base: Optional[str] = None
    api_key: Optional[str] = None
    model: Optional[str] = None
    enabled: Optional[bool] = None
    priority: Optional[int] = None
    max_rpm: Optional[int] = None


class LLMConfigOut(BaseModel):
    id: int
    name: str
    api_base: str
    api_key: str  # 前端显示时脱敏
    model: str
    enabled: bool
    priority: int
    max_rpm: int
    created_at: datetime

    class Config:
        from_attributes = True


# ========== Filter Request/Response ==========
class FilterRequest(BaseModel):
    """单条帖子筛选请求"""
    post: PostSubmit
    rule_ids: Optional[list[int]] = Field(None, description="指定规则ID列表，为空则用所有启用规则")


class FilterResponse(BaseModel):
    """单条帖子筛选结果"""
    post_id: int
    passed: bool
    results: list[FilterResultOut]
    total_rules: int
    passed_rules: int


class BatchFilterRequest(BaseModel):
    """批量筛选请求"""
    posts: list[PostSubmit]
    rule_ids: Optional[list[int]] = None


class BatchFilterResponse(BaseModel):
    """批量筛选结果"""
    total: int
    passed: int
    rejected: int
    results: list[FilterResponse]


# ========== Stats ==========
class StatsOut(BaseModel):
    total_posts: int
    total_rules: int
    total_results: int
    pass_rate: float
    posts_today: int
    llm_configs: int
