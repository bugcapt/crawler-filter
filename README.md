# Crawler Filter 🔍

**爬虫帖子 LLM 智能筛选系统**

语义级内容过滤，告别关键词误杀。

## 架构

```
┌─────────────┐     POST /api/filter/check     ┌──────────────┐
│   爬虫程序   │ ──────────────────────────────→ │   后端 API    │
└─────────────┘                                 │  (FastAPI)    │
                                                │               │
┌─────────────┐     浏览器访问 :3000             │  ┌─────────┐  │
│   前端 UI    │ ←─────────────────────────────→ │  │ 筛选引擎 │  │
│  (React)    │                                 │  └────┬────┘  │
└─────────────┘                                 │       │       │
                                                │  ┌────▼────┐  │
                                                │  │  LLM    │  │
                                                │  │ 多Key   │  │
                                                │  │ 轮询    │  │
                                                │  └─────────┘  │
                                                └──────────────┘
```

## 功能

- **API 筛选接口** — 爬虫 POST 帖子，返回是否通过筛选
- **批量筛选** — 单次最多 100 条
- **规则管理** — 可视化创建/编辑筛选规则（提示词模板）
- **多 LLM 支持** — 填入多个 API Key，按优先级轮询，自动降级
- **筛选历史** — 查看过往筛选记录和详细结果
- **测试面板** — 手动提交帖子测试筛选效果

## 快速开始

### 后端

```bash
cd backend
cp .env.example .env
# 编辑 .env，填入你的 LLM API Key（或启动后在网页端配置）

pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:3000

## API 文档

启动后端后访问 http://localhost:8000/docs （Swagger UI）

### 核心接口

#### 单条筛选
```
POST /api/filter/check
Content-Type: application/json

{
  "post": {
    "source": "my-crawler",
    "title": "帖子标题",
    "content": "帖子正文内容...",
    "url": "https://example.com/post/123",
    "author": "作者名",
    "extra": {"category": "tech"}
  },
  "rule_ids": [1, 2]   // 可选，指定规则ID，为空用所有启用规则
}

// 响应
{
  "post_id": 1,
  "passed": true,         // 是否通过全部规则
  "total_rules": 2,
  "passed_rules": 2,
  "results": [
    {
      "rule_id": 1,
      "passed": true,
      "confidence": 0.92,
      "reason": "内容质量高，有实际价值...",
      "llm_model": "gpt-4o-mini",
      "llm_latency_ms": 1200
    }
  ]
}
```

#### 批量筛选
```
POST /api/filter/batch
{
  "posts": [
    {"source": "crawler-1", "content": "..."},
    {"source": "crawler-1", "content": "..."}
  ]
}
```

## 筛选规则示例

规则的核心是 **提示词模板**，告诉 LLM 如何判断帖子：

```
请判断以下帖子是否值得推送给用户。

帖子标题：{title}
帖子内容：{content}

判断标准：
1. 内容是否有实际信息价值
2. 是否为纯广告、引流或垃圾内容
3. 信息是否可信、完整
4. 是否对目标用户有用

返回 JSON：{"passed": true/false, "confidence": 0.0-1.0, "reason": "简短理由"}
```

## 支持的 LLM

任何 OpenAI 兼容接口均可：

| 服务 | API 地址 | 模型示例 |
|------|---------|---------|
| OpenAI | https://api.openai.com | gpt-4o-mini, gpt-4o |
| DeepSeek | https://api.deepseek.com | deepseek-chat |
| 通义千问 | https://dashscope.aliyuncs.com/compatible-mode | qwen-plus |
| 本地 Ollama | http://localhost:11434 | llama3, qwen2 |

## License

MIT
