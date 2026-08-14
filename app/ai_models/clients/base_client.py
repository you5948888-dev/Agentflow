"""客户端基类"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import httpx
from ..model_manager import get_model_manager
from ..types import ModelType


class BaseClient(ABC):
    """客户端基类"""
    
    def __init__(self, model_type: ModelType, provider_name: str = None):
        self.model_type = model_type
        self.provider_name = provider_name
        self.model_manager = get_model_manager()
    
    def get_url(self) -> str:
        """获取模型URL"""
        return self.model_manager.get_model_url(self.model_type, self.provider_name)
    
    def get_model_name(self) -> str:
        """获取模型名称"""
        return self.model_manager.get_model_name(self.model_type, self.provider_name)
    
    def is_available(self) -> bool:
        """检查模型是否可用"""
        return self.model_manager.is_model_available(self.model_type, self.provider_name)
    
    def get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        provider = self.model_manager.get_provider(self.provider_name)
        if provider:
            return provider.get_headers(self.model_type)
        return {"Content-Type": "application/json"}
    
    def get_request_body(self, **kwargs) -> Dict[str, Any]:
        """获取请求体"""
        provider = self.model_manager.get_provider(self.provider_name)
        if provider:
            return provider.get_request_body(self.model_type, **kwargs)
        return {}
    
    @abstractmethod
    async def call(self, **kwargs) -> Dict[str, Any]:
        """调用模型"""
        pass
    
    async def _make_request(self, url: str, headers: Dict[str, str], body: Dict[str, Any]) -> Dict[str, Any]:
        """发起HTTP请求"""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=headers,
                    json=body,
                    timeout=60.0,
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                return {"error": f"HTTP错误: {e.response.status_code}", "detail": str(e)}
            except httpx.RequestError as e:
                return {"error": f"请求错误: {str(e)}"}
            except Exception as e:
                return {"error": f"未知错误: {str(e)}"}
