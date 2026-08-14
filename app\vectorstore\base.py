"""向量存储抽象基类"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class SearchResult:
    """搜索结果"""
    id: str
    content: str
    score: float
    metadata: Dict[str, Any]


class VectorStore(ABC):
    """向量存储抽象基类"""
    
    @abstractmethod
    def create_collection(self, name: str, dimension: int = 768) -> None:
        """创建集合"""
        pass
    
    @abstractmethod
    def add(
        self,
        ids: List[str],
        contents: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict]] = None,
    ) -> None:
        """添加向量"""
        pass
    
    @abstractmethod
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_expr: Optional[str] = None,
    ) -> List[SearchResult]:
        """搜索相似向量"""
        pass
    
    @abstractmethod
    def delete(self, ids: List[str]) -> None:
        """删除向量"""
        pass
    
    @abstractmethod
    def count(self) -> int:
        """获取向量数量"""
        pass
    
    @abstractmethod
    def drop_collection(self, name: str) -> None:
        """删除集合"""
        pass
