"""公司内网提供商"""

from typing import Dict, Any, Optional
from .base import BaseProvider
from ..types import ModelType, ModelConfig, ProviderConfig


class CompanyInternalProvider(BaseProvider):
    """公司内网提供商"""
    
    def __init__(self, config: ProviderConfig):
        super().__init__(config)
    
    def get_model_config(self, model_type: ModelType) -> Optional[ModelConfig]:
        """获取模型配置"""
        return self.config.get_model(model_type)
    
    def is_available(self) -> bool:
        """检查提供商是否可用"""
        # 检查是否有任何启用的模型
        for model_type in ModelType:
            if self.config.is_model_enabled(model_type):
                return True
        return False
    
    def get_headers(self, model_type: ModelType) -> Dict[str, str]:
        """获取请求头"""
        headers = {
            "Content-Type": "application/json",
        }
        
        model_config = self.get_model_config(model_type)
        if model_config and model_config.api_key:
            headers["Authorization"] = f"Bearer {model_config.api_key}"
        
        return headers
    
    def get_request_body(self, model_type: ModelType, **kwargs) -> Dict[str, Any]:
        """获取请求体"""
        model_config = self.get_model_config(model_type)
        if not model_config:
            return {}
        
        if model_type == ModelType.TEXT:
            return {
                "model": model_config.model_name,
                "messages": kwargs.get("messages", []),
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2048),
            }
        elif model_type == ModelType.EMBEDDING:
            return {
                "model": model_config.model_name,
                "input": kwargs.get("input", ""),
            }
        elif model_type == ModelType.MULTIMODAL:
            return {
                "model": model_config.model_name,
                "messages": kwargs.get("messages", []),
                "temperature": kwargs.get("temperature", 0.7),
                "max_tokens": kwargs.get("max_tokens", 2048),
            }
        
        return {}
