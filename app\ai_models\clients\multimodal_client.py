"""多模态模型客户端"""

from typing import Dict, Any, Optional, List
from .base_client import BaseClient
from ..types import ModelType


class MultimodalClient(BaseClient):
    """多模态模型客户端"""
    
    def __init__(self, provider_name: str = None):
        super().__init__(ModelType.MULTIMODAL, provider_name)
    
    async def call(self, messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """调用多模态模型"""
        if not self.is_available():
            # 如果多模态模型不可用，回退到文本模型
            fallback = kwargs.get("fallback_to_text", True)
            if fallback:
                return await self._fallback_to_text(messages, **kwargs)
            return {"error": "多模态模型不可用"}
        
        url = self.get_url()
        headers = self.get_headers()
        body = self.get_request_body(messages=messages, **kwargs)
        
        # 确保URL正确
        if not url.endswith("/chat/completions"):
            url = f"{url}/chat/completions"
        
        return await self._make_request(url, headers, body)
    
    async def _fallback_to_text(self, messages: List[Dict[str, Any]], **kwargs) -> Dict[str, Any]:
        """回退到文本模型"""
        from .text_client import TextClient
        
        text_client = TextClient(self.provider_name)
        
        # 提取文本内容
        text_messages = []
        for message in messages:
            if isinstance(message.get("content"), str):
                text_messages.append(message)
            elif isinstance(message.get("content"), list):
                # 提取文本部分
                text_content = ""
                for content in message["content"]:
                    if isinstance(content, dict) and content.get("type") == "text":
                        text_content += content.get("text", "")
                if text_content:
                    text_messages.append({"role": message["role"], "content": text_content})
        
        if text_messages:
            return await text_client.call(text_messages, **kwargs)
        
        return {"error": "无法提取消息内容"}
    
    async def chat_with_image(self, text: str, image_url: str, system_prompt: str = None, **kwargs) -> str:
        """带图片的聊天"""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # 构建多模态消息
        user_message = {
            "role": "user",
            "content": [
                {"type": "text", "text": text},
                {"type": "image_url", "image_url": {"url": image_url}},
            ],
        }
        messages.append(user_message)
        
        result = await self.call(messages=messages, **kwargs)
        
        if "error" in result:
            return f"错误: {result['error']}"
        
        try:
            return result["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return "无法解析响应"
