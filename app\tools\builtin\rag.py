"""RAG检索工具"""

from typing import List, Dict, Any, Optional
from ..base import BaseTool


class RAGTool(BaseTool):
    """RAG检索工具"""
    
    def __init__(self, vector_store=None):
        super().__init__(
            name="rag_search",
            description="RAG检索工具，用于从知识库中检索相关信息",
        )
        self.vector_store = vector_store
    
    def execute(self, query: str, top_k: int = 5, **kwargs) -> Dict[str, Any]:
        """执行RAG检索"""
        if not self.vector_store:
            return {"error": "向量存储未配置"}
        
        # 执行检索
        results = self.vector_store.search(query_embedding=query, top_k=top_k)
        
        return {
            "results": results,
            "query": query,
            "top_k": top_k,
        }
    
    def get_schema(self) -> Dict[str, Any]:
        """获取工具参数模式"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "检索查询",
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "返回结果数量",
                            "default": 5,
                        },
                    },
                    "required": ["query"],
                },
            },
        }
