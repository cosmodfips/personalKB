import sys
import os
# 添加项目根目录到 sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)
print(f"Added {project_root} to sys.path")

print("脚本开始运行...")
from sqlmodel import Session, select, create_engine
print("导入 sqlmodel 完成")
try:
    from app.config import settings
    print(f"导入 settings 完成, DB_PATH: {settings.DB_PATH}")
except Exception as e:
    print(f"导入 settings 失败: {e}")
    exit(1)

from app.models.domain import Task, Document
print("导入 models 完成")

def main():
    print("进入 main 函数")
    # 使用同步连接
    db_url = f"sqlite:///{settings.DB_PATH}"
    print(f"连接数据库: {db_url}")
    engine = create_engine(db_url)
    
    try:
        with Session(engine) as session:
            print("--- 检查 Tasks ---")
            tasks = session.exec(select(Task).order_by(Task.created_at.desc()).limit(5)).all()
            print(f"查询到 {len(tasks)} 个任务")
            for t in tasks:
                print(f"Task ID: {t.id}, URL: {t.url}, Status: {t.status}, Doc ID: {t.document_id}, Source: {t.source}")

            print("\n--- 检查 Documents ---")
            docs = session.exec(select(Document).order_by(Document.id.desc()).limit(5)).all()
            print(f"查询到 {len(docs)} 个文档")
            for d in docs:
                print(f"Doc ID: {d.id}, Title: {d.title}, Content Length: {len(d.content_text) if d.content_text else 0}")
    except Exception as e:
        print(f"数据库操作失败: {e}")

if __name__ == "__main__":
    main()
