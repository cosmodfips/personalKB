import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # 基础配置
    PROJECT_NAME: str = "Personal KB Agent"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    
    # 路径配置
    # 使用绝对路径以避免不同启动目录导致的问题
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    DB_PATH: str = os.path.join(DATA_DIR, "kb.sqlite")
    VECTOR_DB_PATH: str = os.path.join(DATA_DIR, "chroma_db")
    
    # LLM & Embedding 配置 (SiliconFlow)
    SILICONFLOW_API_KEY: str = "sk-rvibdwjhmbogmmsbtgrpvndqfjybjzkzwvkwiijrqpxggrlt"
    SILICONFLOW_BASE_URL: str = "https://api.siliconflow.cn/v1/"
    EMBEDDING_MODEL: str = "BAAI/bge-m3"
    CHAT_MODEL: str = "Qwen/Qwen3-8B"
    
    # 性能控制 (资源感知 - 修正版)
    # 剩余内存仅 2GB，保守起见默认并发设为 1
    MAX_CONCURRENT_TASKS: int = 1
    ENABLE_HEADLESS_BROWSER: bool = False

    # CORS 配置 (支持前端分离部署)
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:8999"]

    model_config = {"env_file": ".env"}

settings = Settings()
