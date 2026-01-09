import os
import sys
import logging

# 将项目根目录添加到 pythonpath
sys.path.append(os.getcwd())

from app.config import settings
from app.services.vector_store import vector_store
from openai import OpenAI

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ask_question(question: str):
    print(f"\n🤔 问题: {question}")
    print("-" * 50)

    # 1. 检索 (Retrieval)
    print("🔍 正在检索相关文档...")
    try:
        results = vector_store.query(question, n_results=3)
    except Exception as e:
        print(f"❌ 检索失败: {e}")
        return

    if not results:
        print("⚠️ 未找到相关文档，知识库可能为空。请先通过 API 或插件添加一些内容。")
        return

    context = "\n\n".join(results)
    print(f"📄 找到 {len(results)} 个相关片段:\n{context[:200]}...\n(共 {len(context)} 字符)")

    # 2. 生成 (Generation)
    print("🤖 正在思考...")
    
    prompt = f"""
    请根据以下参考文档回答问题。如果文档中没有相关信息，请直接回答"我不知道"。
    
    参考文档：
    {context}
    
    问题：{question}
    """

    client = OpenAI(
        api_key=settings.SILICONFLOW_API_KEY,
        base_url=settings.SILICONFLOW_BASE_URL
    )

    try:
        response = client.chat.completions.create(
            model=settings.CHAT_MODEL,
            messages=[
                {"role": "system", "content": "你是一个乐于助人的知识库助手。"},
                {"role": "user", "content": prompt}
            ],
            stream=True
        )

        print("-" * 50)
        print("💡 回答:")
        full_response = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end="", flush=True)
                full_response += content
        print("\n" + "-" * 50)
        
    except Exception as e:
        print(f"\n❌ 生成回答失败: {e}")

if __name__ == "__main__":
    print(f"🚀 RAG 测试工具 (基于 {settings.CHAT_MODEL} + {settings.EMBEDDING_MODEL})")
    print(f"📂 向量库路径: {settings.VECTOR_DB_PATH}")
    
    while True:
        q = input("\n请输入问题 (输入 'q' 退出): ")
        if q.lower() in ['q', 'quit', 'exit']:
            break
        ask_question(q)
