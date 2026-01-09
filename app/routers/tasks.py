from fastapi import APIRouter, Depends, HTTPException, Query, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select, func
from typing import List, Optional

from app.core.database import get_session
from app.models.domain import Task, TaskStatus, Document
from app.models.api import TaskCreate, TaskRead, TaskUpdate, PaginatedResponse

router = APIRouter()

def _process_vectorization_background(doc_id: int, content: str, url: str, title: str):
    """
    后台任务：处理文档向量化
    """
    try:
        print(f"BACKGROUND: Starting vectorization for doc {doc_id}")
        if not content or len(content.strip()) <= 50:
            print(f"BACKGROUND: Content too short for doc {doc_id}, skipping.")
            return

        # 动态导入避免循环依赖
        from app.services.vector_store import vector_store
        import logging
        logger = logging.getLogger(__name__)

        chunk_size = 800
        overlap = 100
        text = content
        
        chunks = []
        for i in range(0, len(text), chunk_size - overlap):
            chunk_text = text[i:i + chunk_size]
            if len(chunk_text) > 20: 
                chunks.append({
                    "id": f"{doc_id}_{i}",
                    "text": chunk_text,
                    "metadata": {
                        "doc_id": str(doc_id),
                        "source_url": str(url),
                        "title": title
                    }
                })
        
        if chunks:
            print(f"BACKGROUND: Adding {len(chunks)} chunks to vector store...")
            vector_store.add_documents(chunks)
            print(f"BACKGROUND: Vectorization successful for doc {doc_id}")
            logger.info(f"API: Vectorized {len(chunks)} chunks for doc {doc_id}")
    except Exception as e:
        import logging
        print(f"BACKGROUND: Vectorization failed: {e}")
        import traceback
        traceback.print_exc()
        logging.getLogger(__name__).error(f"Background Vectorization failed: {e}")

@router.post(
    "/", 
    response_model=TaskRead, 
    status_code=status.HTTP_201_CREATED,
    summary="Create a new crawling task",
    description="Submit a URL to the knowledge base. If content is provided (via plugin), it is saved immediately."
)
async def create_task(
    task_in: TaskCreate, 
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):
    """
    提交 URL 抓取任务 或 直接保存内容
    """
    # 检查 URL 是否已存在
    statement = select(Task).where(Task.url == str(task_in.url))
    result = await session.execute(statement)
    existing_task = result.scalar_one_or_none()
    
    # 决定使用的 Task 对象
    current_task = None

    if existing_task:
        # 如果任务已存在
        if not task_in.content:
            # 如果只是纯 URL 提交（爬虫模式），则直接返回现有任务（幂等性）
            return existing_task
        else:
            # 如果是内容提交（插件模式），则复用现有任务，继续添加新文档
            print(f"DEBUG: Reuse existing task {existing_task.id} for new content submission.")
            current_task = existing_task
    else:
        # 如果任务不存在，创建新任务
        current_task = Task(
            url=str(task_in.url),
            status=TaskStatus.PENDING, # 默认为 Pending，如果是直接提交下面会改为 Completed
            source=task_in.source
        )
        session.add(current_task)
        await session.commit()
        await session.refresh(current_task)
        print(f"DEBUG: Created new Task ID: {current_task.id}")

    # 判断是否包含直接提交的内容
    if task_in.content and len(task_in.content.strip()) > 0:
        print(f"DEBUG: Processing direct content submission for URL: {task_in.url}")
        
        # === 插件/直接保存模式 ===
        
        # 1. 更新 Task 状态 (如果是新任务或旧任务)
        current_task.status = TaskStatus.COMPLETED
        current_task.source = task_in.source # 更新来源可能为插件
        session.add(current_task)
        # 注意：这里先不 commit，等 document 创建好了一起处理，或者分步处理

        # 2. 直接创建 Document
        new_doc = Document(
            source_url=str(task_in.url),
            title=task_in.title or str(task_in.url),
            content_text=task_in.content,
            media_type="text",
            task_id=current_task.id
        )
        session.add(new_doc)
        await session.commit()
        await session.refresh(new_doc)
        print(f"DEBUG: Created Document ID: {new_doc.id}")
        
        # 3. 更新 Task 关联 (指向最新的文档)
        current_task.document_id = new_doc.id
        session.add(current_task)
        await session.commit()
        await session.refresh(current_task)
        print(f"DEBUG: Updated Task {current_task.id} with Document ID {new_doc.id}")
        
        # 4. 触发后台向量化 (非阻塞)
        background_tasks.add_task(
            _process_vectorization_background, 
            new_doc.id, 
            new_doc.content_text, 
            str(task_in.url), 
            new_doc.title
        )
        
        return current_task
    
    # === 仅 URL 提交模式 (爬虫) ===
    return current_task

@router.get(
    "/{task_id}", 
    response_model=TaskRead,
    summary="Get task status",
    description="Retrieve the current status and result of a specific task."
)
async def get_task(
    task_id: int, 
    session: AsyncSession = Depends(get_session)
):
    """
    获取单个任务状态
    """
    task = await session.get(Task, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Task with ID {task_id} not found"
        )
    return task

@router.patch(
    "/{task_id}",
    response_model=TaskRead,
    summary="Update task",
    description="Update task details like title."
)
async def update_task(
    task_id: int,
    task_update: TaskUpdate,
    session: AsyncSession = Depends(get_session)
):
    """
    更新任务 (目前支持修改标题)
    """
    task = await session.get(Task, task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with ID {task_id} not found"
        )
    
    if task_update.title is not None:
        task.title = task_update.title
        
        # 如果有关联文档，同步更新文档标题 (可选，保持一致性)
        if task.document_id:
            doc = await session.get(Document, task.document_id)
            if doc:
                doc.title = task_update.title
                session.add(doc)
    
    task.updated_at = func.now()
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task

@router.get(
    "/", 
    response_model=dict,
    summary="List all tasks",
    description="Get a paginated list of tasks with optional filtering."
)
async def list_tasks(
    status: Optional[TaskStatus] = Query(None, description="Filter by task status"),
    limit: int = Query(10, ge=1, le=100, description="Page size"),
    offset: int = Query(0, ge=0, description="Page offset"),
    session: AsyncSession = Depends(get_session)
):
    """
    获取任务列表 (支持分页和筛选)
    返回格式遵循规范: { "data": [...], "pagination": {...} }
    """
    # 构建查询
    query = select(Task)
    if status:
        query = query.where(Task.status == status)
    
    # 计算总数 (优化：使用 count)
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar_one()
    
    # 分页查询
    query = query.offset(offset).limit(limit).order_by(Task.created_at.desc())
    result = await session.execute(query)
    tasks = result.scalars().all()
    
    return {
        "data": tasks,
        "pagination": {
            "total": total,
            "limit": limit,
            "offset": offset
        }
    }

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a task")
async def delete_task(
    task_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    删除任务及相关数据 (Document, Vector Data)
    """
    # 1. 获取任务
    task = await session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # 2. 获取关联文档 (如果有)
    doc_id_to_delete = None
    if task.document_id:
        doc_id_to_delete = str(task.document_id)
        # 删除 Document 记录
        stmt = select(Document).where(Document.id == task.document_id)
        result = await session.execute(stmt)
        doc = result.scalar_one_or_none()
        if doc:
            await session.delete(doc)

    # 3. 删除任务
    await session.delete(task)
    await session.commit()

    # 4. 删除向量库数据 (如果在 Vector Store 中)
    if doc_id_to_delete:
        try:
            # 动态导入避免循环依赖
            from app.services.vector_store import vector_store
            vector_store.delete_document(doc_id_to_delete)
        except Exception as e:
            print(f"Warning: Failed to delete vector data: {e}")
    
    return None
