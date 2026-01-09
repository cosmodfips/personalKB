import asyncio
import logging
from datetime import datetime
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.domain import Task, TaskStatus, Document
from app.services.crawler import crawler
from app.config import settings

logger = logging.getLogger(__name__)

class TaskWorker:
    """
    后台任务消费者
    负责从数据库轮询 PENDING 状态的任务并执行
    """
    
    def __init__(self):
        self.is_running = False
        # 信号量控制并发数
        self.semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_TASKS)

    async def start(self):
        """启动 Worker 循环"""
        self.is_running = True
        logger.info(f"🚀 Task Worker started with concurrency limit: {settings.MAX_CONCURRENT_TASKS}")
        
        while self.is_running:
            try:
                # 1. 获取任务
                # 注意：这里使用独立的 session，确保每次循环都是新的事务
                async with AsyncSessionLocal() as session:
                    task_id = await self._fetch_and_lock_task(session)
                    
                if task_id:
                    # 2. 异步处理任务 (受信号量限制)
                    # 使用 asyncio.create_task 不阻塞主循环，但通过 semaphore 限制并发
                    asyncio.create_task(self._process_task_wrapper(task_id))
                else:
                    # 无任务时休眠，避免空转 CPU
                    # 使用 wait_for 支持快速响应停止信号
                    try:
                        await asyncio.sleep(2)
                    except asyncio.CancelledError:
                        logger.info("Worker sleep cancelled.")
                        break
                    
            except asyncio.CancelledError:
                logger.info("Worker task cancelled.")
                break
            except Exception as e:
                logger.error(f"Error in worker loop: {e}")
                await asyncio.sleep(5)
        
        logger.info("🛑 Task Worker loop exited.")

    def stop(self):
        """停止 Worker"""
        self.is_running = False
        logger.info("🛑 Task Worker stopping...")

    async def _fetch_and_lock_task(self, session: AsyncSession) -> int | None:
        """原子性获取并锁定任务 (简化版：乐观锁)"""
        # 查找一个 PENDING 任务
        statement = select(Task).where(Task.status == TaskStatus.PENDING).order_by(Task.created_at).limit(1)
        result = await session.execute(statement)
        task = result.scalar_one_or_none()
        
        if task:
            # 立即标记为 PROCESSING
            task.status = TaskStatus.PROCESSING
            task.updated_at = datetime.utcnow()
            await session.commit()
            return task.id
        return None

    async def _process_task_wrapper(self, task_id: int):
        """包装处理逻辑，控制并发"""
        async with self.semaphore:
            await self._process_task(task_id)

    async def _process_task(self, task_id: int):
        """执行具体的任务逻辑"""
        logger.info(f"Processing task {task_id}...")
        
        async with AsyncSessionLocal() as session:
            task = await session.get(Task, task_id)
            if not task:
                return

            try:
                # 1. 执行抓取
                result = await crawler.fetch_and_parse(task.url)
                
                # 2. 创建 Document
                doc = Document(
                    source_url=task.url,
                    title=result["title"],
                    summary=result["summary"],
                    content_text=result["content"],
                    # 如果有 html 也可以存，这里暂存 summary 字段里或者扩展字段
                    media_type="text",
                    task_id=task.id
                )
                session.add(doc)
                await session.flush() # 获取 doc.id
                
                # 3. 向量化处理
                if doc.content_text and len(doc.content_text.strip()) > 50:
                    try:
                        from app.services.vector_store import vector_store
                        
                        # 简单的切片策略：每 800 字符一片，重叠 100 字符
                        chunk_size = 800
                        overlap = 100
                        text = doc.content_text
                        
                        chunks = []
                        for i in range(0, len(text), chunk_size - overlap):
                            chunk_text = text[i:i + chunk_size]
                            if len(chunk_text) > 20: # 忽略太短的碎片
                                chunks.append({
                                    "id": f"{doc.id}_{i}",
                                    "text": chunk_text,
                                    "metadata": {
                                        "doc_id": str(doc.id),
                                        "source_url": task.url,
                                        "title": doc.title
                                    }
                                })
                        
                        # 存入 ChromaDB
                        # 注意：这里是同步调用，可能会短暂阻塞 Worker Loop
                        # 考虑到低配单并发，这是可接受的。如果并发高，应该放到 ThreadPoolExecutor
                        if chunks:
                            vector_store.add_documents(chunks)
                            logger.info(f"Vectorized {len(chunks)} chunks for task {task_id}")
                            
                    except Exception as ve:
                        logger.error(f"Vectorization failed for task {task_id}: {ve}")
                        # 向量化失败不应导致任务整体失败，只记录日志
                
                # 4. 更新 Task 状态 (成功)
                task.status = TaskStatus.COMPLETED
                task.document_id = doc.id
                task.updated_at = datetime.utcnow()
                task.error_msg = None # 清除之前的错误信息
                
                await session.commit()
                logger.info(f"✅ Task {task_id} completed successfully.")

            except Exception as e:
                logger.error(f"❌ Task {task_id} failed: {e}")
                await session.rollback() # 回滚之前的操作
                
                # 重新获取 task (因为 rollback 可能导致对象过期)
                task = await session.get(Task, task_id)
                
                # 4. 更新 Task 状态 (失败)
                task.retry_count += 1
                task.error_msg = str(e)[:500] # 截断错误信息
                task.updated_at = datetime.utcnow()
                
                if task.retry_count >= 3:
                    task.status = TaskStatus.FAILED
                    logger.error(f"Task {task_id} failed permanently after 3 retries.")
                else:
                    task.status = TaskStatus.PENDING # 重新放回队列
                    logger.info(f"Task {task_id} scheduled for retry ({task.retry_count}/3).")
                
                await session.commit()

# 单例实例
worker = TaskWorker()
