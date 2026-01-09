from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional
from datetime import datetime
from app.models.domain import TaskStatus, TaskSource
import uuid

# --- 响应包装器 ---
class ResponseBase(BaseModel):
    pass

class PaginatedResponse(ResponseBase):
    total: int
    limit: int
    offset: int

# --- Task Schema ---

# 创建任务请求
class TaskCreate(BaseModel):
    url: HttpUrl = Field(..., description="需要抓取的完整 URL")
    priority: int = Field(default=0, description="优先级 (暂未启用)")
    
    # 插件/手动采集扩展字段
    source: TaskSource = Field(default=TaskSource.CRAWLER, description="任务来源")
    title: Optional[str] = Field(default=None, description="[插件] 页面标题")
    content: Optional[str] = Field(default=None, description="[插件] 直接提交的正文内容")

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, description="更新任务标题")

# 任务响应详情
class TaskRead(BaseModel):
    id: int
    url: HttpUrl
    title: Optional[str] = None
    status: TaskStatus
    source: TaskSource
    created_at: datetime
    updated_at: datetime
    retry_count: int
    error_msg: Optional[str] = None
    document_id: Optional[uuid.UUID] = None

# --- Document Schema ---

# 文档响应详情
class DocumentRead(BaseModel):
    id: uuid.UUID
    source_url: str
    title: Optional[str] = None
    summary: Optional[str] = None
    media_type: str
    tags: List[str] = []
    created_at: datetime

# --- Chat Schema ---

class ChatRequest(BaseModel):
    query: str = Field(..., description="User question")
    limit: int = Field(default=3, ge=1, le=10, description="Number of context chunks to retrieve")
    session_id: Optional[uuid.UUID] = Field(default=None, description="Optional session ID for context memory")

class ChatResponse(BaseModel):
    answer: str
    sources: List[str] = []
    context: Optional[str] = None # Debug info
    session_id: Optional[uuid.UUID] = None

# --- Session API Schema ---

class SessionCreate(BaseModel):
    title: Optional[str] = "New Chat"

class SessionRead(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime

class SessionUpdate(BaseModel):
    title: str

class MessageRead(BaseModel):
    id: int
    role: str
    content: str
    sources: Optional[List[str]] = None
    created_at: datetime
