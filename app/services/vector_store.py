import chromadb
from chromadb.utils import embedding_functions
from openai import OpenAI
import logging
from typing import List, Dict, Any
from app.config import settings

logger = logging.getLogger(__name__)

class SiliconFlowEmbeddingFunction(embedding_functions.EmbeddingFunction):
    """
    自定义 Embedding Function 以适配 SiliconFlow API
    ChromaDB 默认的 OpenAI Embedding Function 可能不完全兼容 Base URL 的某些行为
    或者我们需要更精细的控制
    """
    def __init__(self, api_key: str, base_url: str, model_name: str):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model_name = model_name

    def __call__(self, input: List[str]) -> List[List[float]]:
        # 移除空字符串，避免 API 报错
        valid_inputs = [text for text in input if text.strip()]
        if not valid_inputs:
            return []
            
        try:
            # 这里的 model 参数需要和 SiliconFlow 支持的一致
            response = self.client.embeddings.create(
                model=self.model_name,
                input=valid_inputs
            )
            # 保证返回顺序与输入一致 (OpenAI API 通常保证这一点)
            return [data.embedding for data in response.data]
        except Exception as e:
            logger.error(f"Embedding failed: {e}")
            raise e

class VectorStore:
    """
    向量数据库服务 (基于 ChromaDB)
    """
    def __init__(self):
        # 初始化 ChromaDB 客户端 (持久化到磁盘)
        self.client = chromadb.PersistentClient(path=settings.VECTOR_DB_PATH)
        
        # 初始化 Embedding 函数
        self.embedding_fn = SiliconFlowEmbeddingFunction(
            api_key=settings.SILICONFLOW_API_KEY,
            base_url=settings.SILICONFLOW_BASE_URL,
            model_name=settings.EMBEDDING_MODEL
        )
        
        # 获取或创建集合
        self.collection = self.client.get_or_create_collection(
            name="kb_documents",
            embedding_function=self.embedding_fn
        )

    def add_documents(self, documents: List[Dict[str, Any]]):
        """
        添加文档到向量库
        documents: [{"id": "doc_id_chunk_1", "text": "...", "metadata": {...}}, ...]
        """
        if not documents:
            return

        ids = [doc["id"] for doc in documents]
        documents_text = [doc["text"] for doc in documents]
        metadatas = [doc["metadata"] for doc in documents]

        try:
            self.collection.add(
                ids=ids,
                documents=documents_text,
                metadatas=metadatas
            )
            logger.info(f"Added {len(documents)} chunks to vector store")
        except Exception as e:
            logger.error(f"Failed to add documents to vector store: {e}")
            raise e

    def query(self, query_text: str, n_results: int = 5) -> List[str]:
        """
        查询相似文档
        返回文本列表
        """
        try:
            results = self.collection.query(
                query_texts=[query_text],
                n_results=n_results
            )
            # results["documents"] 是一个 list of list
            return results["documents"][0] if results["documents"] else []
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return []

    def count(self) -> int:
        return self.collection.count()

# 单例实例
vector_store = VectorStore()
