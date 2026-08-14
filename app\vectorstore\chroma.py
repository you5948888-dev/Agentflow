"""ChromaDB向量存储实现"""

from typing import List, Dict, Any, Optional
import chromadb
from .base import VectorStore, SearchResult


class ChromaVectorStore(VectorStore):
    """ChromaDB向量存储"""
    
    def __init__(self, persist_directory: str = "data/vectorstore"):
        # 使用新的客户端构造方式
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = None
    
    def create_collection(self, name: str, dimension: int = 768) -> None:
        self.collection = self.client.get_or_create_collection(
            name=name,
            metadata={"hnsw:space": "cosine"},
        )
    
    def add(
        self,
        ids: List[str],
        contents: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict]] = None,
    ) -> None:
        # 确保metadatas不为空
        if metadatas is None:
            metadatas = [{"source": "default"} for _ in range(len(ids))]
        
        self.collection.add(
            ids=ids,
            documents=contents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_expr: Optional[str] = None,
    ) -> List[SearchResult]:
        kwargs = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
        }
        if filter_expr:
            kwargs["where"] = filter_expr
        
        results = self.collection.query(**kwargs)
        
        return [
            SearchResult(
                id=results["ids"][0][i],
                content=results["documents"][0][i],
                score=1 - results["distances"][0][i],  # 转换为相似度
                metadata=results["metadatas"][0][i] if results["metadatas"] else {},
            )
            for i in range(len(results["ids"][0]))
        ]
    
    def delete(self, ids: List[str]) -> None:
        self.collection.delete(ids=ids)
    
    def count(self) -> int:
        return self.collection.count()
    
    def drop_collection(self, name: str) -> None:
        self.client.delete_collection(name)
