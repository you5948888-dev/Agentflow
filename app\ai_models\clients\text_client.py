"""文本模型客户端"""

from typing import Dict, Any, Optional, List
from .base_client import BaseClient
from ..types import ModelType


class TextClient(BaseClient):
    """文本模型客户端"""
    
    def __init__(self, provider_name: str = None):
        super().__init__(ModelType.TEXT, provider_name)
    
    async def call(self, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        """调用文本模型"""
        if not self.is_available():
            return {"error": "文本模型不可用"}
        
        url = self.get_url()
        headers = self.get_headers()
        body = self.get_request_body(messages=messages, **kwargs)
        
        # 确保URL正确
        if not url.endswith("/chat/completions"):
            url = f"{url}/chat/completions"
        
        return await self._make_request(url, headers, body)
    
    async def chat(self, message: str, system_prompt: str = None, **kwargs) -> str:
        """聊天接口"""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": message})
        
        result = await self.call(messages=messages, **kwargs)
        
        if "error" in result:
            return f"错误: {result['error']}"
        
        # 提取回复内容
        try:
            return result["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return "无法解析响应"
    
    async def complete(self, prompt: str, **kwargs) -> str:
        """补全接口"""
        messages = [{"role": "user", "content": prompt}]
        result = await self.call(messages=messages, **kwargs)
        
        if "error" in result:
            return f"错误: {result['error']}"
        
        try:
            return result["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return "无法解析响应"
