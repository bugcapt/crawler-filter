from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db import Base


class FilterRule(Base):
    """用户定义的筛选规则"""
    __tablename__ = "filter_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="规则名称")
    description = Column(Text, default="", comment="规则描述")
    prompt_template = Column(Text, nullable=False, comment="LLM 提示词模板")
    pass_label = Column(String(50), default="PASS", comment="通过标签")
    reject_label = Column(String(50), default="REJECT", comment="拒绝标签")
    threshold = Column(Float, default=0.7, comment="置信度阈值 0-1")
    enabled = Column(Boolean, default=True, comment="是否启用")
    priority = Column(Integer, default=0, comment="优先级，越大越先执行")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    results = relationship("FilterResult", back_populates="rule")


class Post(Base):
    """爬虫提交的帖子"""
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source = Column(String(100), default="unknown", comment="来源爬虫标识")
    title = Column(String(500), default="", comment="帖子标题")
    content = Column(Text, nullable=False, comment="帖子内容")
    url = Column(String(2000), default="", comment="原文链接")
    author = Column(String(200), default="", comment="作者")
    extra = Column(JSON, default=dict, comment="扩展字段，爬虫自定义数据")
    submitted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    results = relationship("FilterResult", back_populates="post")


class FilterResult(Base):
    """筛选结果"""
    __tablename__ = "filter_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    rule_id = Column(Integer, ForeignKey("filter_rules.id"), nullable=False)
    passed = Column(Boolean, nullable=False, comment="是否通过筛选")
    confidence = Column(Float, default=0.0, comment="置信度 0-1")
    reason = Column(Text, default="", comment="LLM 给出的理由")
    llm_model = Column(String(100), default="", comment="使用的模型")
    llm_latency_ms = Column(Integer, default=0, comment="LLM 耗时(ms)")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    post = relationship("Post", back_populates="results")
    rule = relationship("FilterRule", back_populates="results")


class LLMConfig(Base):
    """LLM API 配置"""
    __tablename__ = "llm_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="配置名称")
    api_base = Column(String(500), nullable=False, comment="API 地址")
    api_key = Column(String(500), nullable=False, comment="API Key")
    model = Column(String(100), nullable=False, comment="模型名称")
    enabled = Column(Boolean, default=True, comment="是否启用")
    priority = Column(Integer, default=0, comment="优先级，越大越先使用")
    max_rpm = Column(Integer, default=60, comment="每分钟最大请求数")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
