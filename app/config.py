import os
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # 基础配置
    PROJECT_NAME: str = "Personal KB Agent"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    DEBUG: bool = False
    
    # 路径配置
    # 使用绝对路径以避免不同启动目录导致的问题
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    DB_PATH: str = os.path.join(DATA_DIR, "kb.sqlite")
    VECTOR_DB_PATH: str = os.path.join(DATA_DIR, "chroma_db")
    
    # LLM & Embedding 配置
    # 支持 SiliconFlow 或 本地 Ollama
    # 如果使用 Ollama:
    # 1. 设置 SILICONFLOW_BASE_URL="http://localhost:11434/v1/"
    # 2. 设置 SILICONFLOW_API_KEY="ollama" (任意非空字符串)
    # 3. 修改 CHAT_MODEL 为你的 ollama 模型名称 (如 "llama3", "mistral")
    # 4. 修改 EMBEDDING_MODEL 为你的 ollama embedding 模型 (如 "nomic-embed-text")
    SILICONFLOW_API_KEY: str
    SILICONFLOW_BASE_URL: str = "https://api.siliconflow.cn/v1/"
    EMBEDDING_MODEL: str = "BAAI/bge-m3" # 修改此处以更换 Embedding 模型
    CHAT_MODEL: str = "Qwen/Qwen3-8B"   # 修改此处以更换 LLM 模型
    
    # 性能控制 (资源感知 - 修正版)
    # 剩余内存仅 2GB，保守起见默认并发设为 1
    MAX_CONCURRENT_TASKS: int = 1
    ENABLE_HEADLESS_BROWSER: bool = False

    # CORS 配置 (支持前端分离部署)
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:8999"]

    model_config = {"env_file": ".env"}

settings = Settings()
