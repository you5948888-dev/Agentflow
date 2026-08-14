"""向量存储工厂"""

from typing import Optional
from .base import VectorStore
from .chroma import ChromaVectorStore
from ..core import get_logger, get_config

logger = get_logger(__name__)


class VectorStoreFactory:
    """向量存储工厂"""
    
    _instance: Optional[VectorStore] = None
    
    @classmethod
    def create(
        self,
        backend: Optional[str] = None,
        **kwargs,
    ) -> VectorStore:
        """创建向量存储实例
        
        Args:
            backend: 后端类型 (chroma/milvus)
            **kwargs: 额外参数
        
        Returns:
            VectorStore实例
        """
        # 从配置获取默认后端
        if backend is None:
            backend = get_config("vectorstore.backend", "chroma")
        
        logger.info(f"创建向量存储: {backend}")
        
        if backend == "milvus":
            # 延迟导入Milvus
            try:
                from .milvus import MilvusVectorStore
            except ImportError:
                raise ImportError("pymilvus未安装，请运行: pip install pymilvus>=2.3.0")
            
            config = get_config("vectorstore.milvus", {})
            return MilvusVectorStore(
                host=config.get("host", "localhost"),
                port=config.get("port", 19530),
                user=config.get("user", ""),
                password=config.get("password", ""),
            )
        else:
            # 默认使用ChromaDB
            config = get_config("vectorstore.chroma", {})
            return ChromaVectorStore(
                persist_directory=config.get("persist_directory", "data/vectorstore"),
            )
    
    @classmethod
    def get_instance(cls) -> VectorStore:
        """获取单例实例"""
        if cls._instance is None:
            cls._instance = cls.create()
        return cls._instance
