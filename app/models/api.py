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

# 任务响应详情
class TaskRead(BaseModel):
    id: int
    url: HttpUrl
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
