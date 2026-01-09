from typing import List, Optional
from datetime import datetime
from enum import Enum
from sqlmodel import Field, SQLModel, JSON
import uuid

# 任务状态枚举
class TaskStatus(str, Enum):
    PENDING = "pending"         # 等待处理
    PROCESSING = "processing"   # 处理中
    COMPLETED = "completed"     # 处理完成
    FAILED = "failed"           # 处理失败 (自动重试耗尽)
    HUMAN_REQUIRED = "human_required" # 需要人工介入 (爬虫失败且无法自动修复)

class TaskSource(str, Enum):
    CRAWLER = "crawler"     # 后端爬虫抓取
    PLUGIN = "plugin"       # 浏览器插件采集
    UPLOAD = "upload"       # 手动上传

# 任务表 (Task Queue)
class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    url: str = Field(index=True, unique=True)  # 唯一索引，防止重复提交
    title: Optional[str] = Field(default=None, description="任务标题/页面标题")
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    source: TaskSource = Field(default=TaskSource.CRAWLER) # 任务来源
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    retry_count: int = Field(default=0)
    error_msg: Optional[str] = None
    
    # 关联文档ID (如果处理成功)
    document_id: Optional[uuid.UUID] = None

# 文档元数据表 (Document Metadata)
class Document(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    source_url: str = Field(index=True)
    title: Optional[str] = None
    summary: Optional[str] = None
    
    # 内容存储
    content_text: Optional[str] = Field(default=None, description="纯文本内容，用于全文检索和直接展示")
    content_path: Optional[str] = Field(default=None, description="文件存储路径，用于图片/视频或超长文本")
    
    # 类型标识
    media_type: str = Field(default="text") # text, image, video
    
    # 标签 (使用 JSON 存储列表)
    tags: List[str] = Field(default_factory=list, sa_type=JSON)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # 原始任务ID
    task_id: Optional[int] = Field(default=None, foreign_key="task.id")

# --- 会话管理模型 ---

class ChatSession(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(default="New Chat")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class ChatMessage(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    session_id: uuid.UUID = Field(foreign_key="chatsession.id", index=True)
    role: str = Field(..., description="user or assistant")
    content: str = Field(...)
    # 可选：引用来源 (JSON 列表)
    sources: Optional[List[str]] = Field(default=None, sa_type=JSON)
    created_at: datetime = Field(default_factory=datetime.utcnow)
