"""向量存储模块"""

from .base import VectorStore, SearchResult
from .chroma import ChromaVectorStore

# 尝试导入Milvus，如果失败则跳过
try:
    from .milvus import MilvusVectorStore
except ImportError:
    MilvusVectorStore = None

from .factory import VectorStoreFactory

__all__ = [
    "VectorStore",
    "SearchResult",
    "ChromaVectorStore",
    "MilvusVectorStore",
    "VectorStoreFactory",
]
