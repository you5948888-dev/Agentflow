"""向量模型客户端"""

from typing import Dict, Any, Optional, List
from .base_client import BaseClient
from ..types import ModelType


class EmbeddingClient(BaseClient):
    """向量模型客户端"""
    
    def __init__(self, provider_name: str = None):
        super().__init__(ModelType.EMBEDDING, provider_name)
    
    async def call(self, input_text: str, **kwargs) -> Dict[str, Any]:
        """调用向量模型"""
        if not self.is_available():
            return {"error": "向量模型不可用"}
        
        url = self.get_url()
        headers = self.get_headers()
        body = self.get_request_body(input=input_text, **kwargs)
        
        # 确保URL正确
        if not url.endswith("/embeddings"):
            url = f"{url}/embeddings"
        
        return await self._make_request(url, headers, body)
    
    async def embed(self, text: str, **kwargs) -> List[float]:
        """获取文本向量"""
        result = await self.call(input_text=text, **kwargs)
        
        if "error" in result:
            return []
        
        try:
            return result["data"][0]["embedding"]
        except (KeyError, IndexError):
            return []
    
    async def embed_batch(self, texts: List[str], **kwargs) -> List[List[float]]:
        """批量获取文本向量"""
        results = []
        for text in texts:
            embedding = await self.embed(text, **kwargs)
            results.append(embedding)
        return results
