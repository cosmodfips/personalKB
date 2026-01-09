import os
import sys
import logging

# 将项目根目录添加到 pythonpath
sys.path.append(os.getcwd())

from app.config import settings
from app.services.vector_store import vector_store

# 配置日志
logging.basicConfig(level=logging.INFO)

def inspect_db():
    print(f"📂 正在检查向量库: {settings.VECTOR_DB_PATH}")
    
    try:
        count = vector_store.count()
        print(f"✅ 向量库连接成功")
        print(f"📊 当前存储的文档片段总数: {count}")
        
        if count > 0:
            print("\n🔍 显示最近添加的 5 条数据:")
            # ChromaDB 的 peek 方法已被弃用或行为变更，我们用 query 或 get
            # 这里直接从 collection 获取数据
            data = vector_store.collection.get(
                limit=5,
                include=["metadatas", "documents"]
            )
            
            for i in range(len(data["ids"])):
                print(f"\n--- 片段 {i+1} ---")
                print(f"ID: {data['ids'][i]}")
                print(f"Metadata: {data['metadatas'][i]}")
                print(f"Content Preview: {data['documents'][i][:100]}...") # 只显示前100字
                
        else:
            print("\n⚠️ 向量库是空的。请先添加一些任务。")
            
    except Exception as e:
        print(f"❌ 读取向量库失败: {e}")

if __name__ == "__main__":
    inspect_db()
