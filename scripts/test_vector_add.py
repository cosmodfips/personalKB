print("Step 1: Imports started")
import sys
import os
# 添加项目根目录到 sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
print("Step 2: Sys path added")

try:
    print("Step 3: Importing settings")
    from app.config import settings
    print("Step 4: Settings imported")
    
    print("Step 5: Importing vector_store (this might be slow)")
    from app.services.vector_store import vector_store
    print("Step 6: vector_store imported")
except Exception as e:
    print(f"Import failed: {e}")
    exit(1)

def main():
    print("开始测试向量库添加...")
    
    # 模拟数据
    chunks = [
        {
            "id": "test_doc_1_0",
            "text": "这是一个测试文档，用于验证向量库写入功能是否正常。包含一些中文内容。",
            "metadata": {
                "doc_id": "test_doc_1",
                "source_url": "http://test.com",
                "title": "测试文档"
            }
        }
    ]
    
    try:
        print(f"尝试添加 {len(chunks)} 个分块...")
        # 打印一下 embedding function 的配置
        print(f"Embedding Model: {vector_store.embedding_fn.model_name}")
        print(f"Base URL: {vector_store.embedding_fn.client.base_url}")
        
        vector_store.add_documents(chunks)
        print("✅ 向量库添加成功！")
        
        # 验证是否真的进去了
        count = vector_store.collection.count()
        print(f"当前向量库总数: {count}")
        
    except Exception as e:
        print(f"❌ 向量库添加失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
