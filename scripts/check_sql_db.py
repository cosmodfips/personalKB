import asyncio
from sqlalchemy.future import select
from app.core.database import get_session
from app.models.domain import Task, Document

async def main():
    async for session in get_session():
        print("--- 检查 Tasks ---")
        result = await session.execute(select(Task).order_by(Task.created_at.desc()).limit(5))
        tasks = result.scalars().all()
        for t in tasks:
            print(f"Task ID: {t.id}, URL: {t.url}, Status: {t.status}, Doc ID: {t.document_id}")

        print("\n--- 检查 Documents ---")
        result = await session.execute(select(Document).order_by(Document.id.desc()).limit(5))
        docs = result.scalars().all()
        for d in docs:
            print(f"Doc ID: {d.id}, Title: {d.title}, Content Length: {len(d.content_text) if d.content_text else 0}")

if __name__ == "__main__":
    asyncio.run(main())
