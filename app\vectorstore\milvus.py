"""Milvus向量存储实现"""

from typing import List, Dict, Any, Optional
from pymilvus import (
    connections,
    Collection,
    FieldSchema,
    CollectionSchema,
    DataType,
    utility,
)
from .base import VectorStore, SearchResult


class MilvusVectorStore(VectorStore):
    """Milvus向量存储"""
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 19530,
        user: str = "",
        password: str = "",
    ):
        """初始化Milvus连接"""
        connections.connect(
            alias="default",
            host=host,
            port=port,
            user=user,
            password=password,
        )
        self.collection = None
    
    def create_collection(self, name: str, dimension: int = 768) -> None:
        """创建集合"""
        # 检查集合是否存在
        if utility.has_collection(name):
            self.collection = Collection(name)
            return
        
        # 定义字段
        fields = [
            FieldSchema(
                name="id",
                dtype=DataType.VARCHAR,
                is_primary=True,
                max_length=64,
            ),
            FieldSchema(
                name="content",
                dtype=DataType.VARCHAR,
                max_length=65535,
            ),
            FieldSchema(
                name="embedding",
                dtype=DataType.FLOAT_VECTOR,
                dim=dimension,
            ),
            FieldSchema(
                name="metadata",
                dtype=DataType.JSON,
            ),
        ]
        
        # 创建集合
        schema = CollectionSchema(fields, description="AgentFlow vector store")
        self.collection = Collection(name, schema)
        
        # 创建索引
        index_params = {
            "metric_type": "COSINE",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 1024},
        }
        self.collection.create_index("embedding", index_params)
    
    def add(
        self,
        ids: List[str],
        contents: List[str],
        embeddings: List[List[float]],
        metadatas: Optional[List[Dict]] = None,
    ) -> None:
        """添加向量"""
        data = [
            ids,
            contents,
            embeddings,
            metadatas or [{}] * len(ids),
        ]
        self.collection.insert(data)
        self.collection.flush()
    
    def search(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        filter_expr: Optional[str] = None,
    ) -> List[SearchResult]:
        """搜索相似向量"""
        # 加载集合到内存
        self.collection.load()
        
        # 搜索参数
        search_params = {
            "metric_type": "COSINE",
            "params": {"nprobe": 16},
        }
        
        # 执行搜索
        results = self.collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param=search_params,
            limit=top_k,
            expr=filter_expr,
            output_fields=["content", "metadata"],
        )
        
        # 解析结果
        search_results = []
        for hits in results:
            for hit in hits:
                search_results.append(SearchResult(
                    id=hit.id,
                    content=hit.entity.get("content", ""),
                    score=hit.score,
                    metadata=hit.entity.get("metadata", {}),
                ))
        
        return search_results
    
    def delete(self, ids: List[str]) -> None:
        """删除向量"""
        expr = f'id in {ids}'
        self.collection.delete(expr)
    
    def count(self) -> int:
        """获取向量数量"""
        self.collection.flush()
        return self.collection.num_entities
    
    def drop_collection(self, name: str) -> None:
        """删除集合"""
        if utility.has_collection(name):
            utility.drop_collection(name)
    
    def close(self) -> None:
        """关闭连接"""
        connections.disconnect("default")
