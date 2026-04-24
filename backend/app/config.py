from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./crawler_filter.db"

    # LLM - 支持多个 API，逗号分隔，自动轮询降级
    LLM_API_KEYS: str = ""  # 格式: "key1,key2,key3"
    LLM_API_BASES: str = ""  # 格式: "https://api.openai.com/v1,https://api.deepseek.com/v1"
    LLM_MODEL: str = "gpt-4o-mini"
    LLM_TIMEOUT: int = 30
    LLM_MAX_RETRIES: int = 2

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    class Config:
        env_file = ".env"


settings = Settings()
