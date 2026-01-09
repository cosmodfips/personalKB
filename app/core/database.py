from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings
import os

# 确保数据目录存在
os.makedirs(os.path.dirname(settings.DB_PATH), exist_ok=True)

# 数据库连接字符串 (SQLite)
# 同步连接 (用于初始化脚本)
DATABASE_URL_SYNC = f"sqlite:///{settings.DB_PATH}"
# 异步连接 (用于 FastAPI 应用)
DATABASE_URL_ASYNC = f"sqlite+aiosqlite:///{settings.DB_PATH}"

# 创建引擎
engine = create_engine(DATABASE_URL_SYNC, echo=False)
async_engine = create_async_engine(DATABASE_URL_ASYNC, echo=False)

# 创建异步 Session 工厂
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# 初始化数据库 (同步方法，用于脚本)
def init_db():
    from app.models import domain  # 确保模型被导入
    SQLModel.metadata.create_all(engine)

# 获取数据库会话 (Dependency)
async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session
