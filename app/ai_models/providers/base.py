"""提供商基类"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from ..types import ModelType, ModelConfig, ProviderConfig


class BaseProvider(ABC):
    """提供商基类"""
    
    def __init__(self, config: ProviderConfig):
        self.config = config
    
    @abstractmethod
    def get_model_config(self, model_type: ModelType) -> Optional[ModelConfig]:
        """获取模型配置"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """检查提供商是否可用"""
        pass
    
    @abstractmethod
    def get_headers(self, model_type: ModelType) -> Dict[str, str]:
        """获取请求头"""
        pass
    
    @abstractmethod
    def get_request_body(self, model_type: ModelType, **kwargs) -> Dict[str, Any]:
        """获取请求体"""
        pass
    
    def get_model_url(self, model_type: ModelType) -> str:
        """获取模型URL"""
        model_config = self.get_model_config(model_type)
        if model_config:
            return model_config.url
        return ""
    
    def get_model_name(self, model_type: ModelType) -> str:
        """获取模型名称"""
        model_config = self.get_model_config(model_type)
        if model_config:
            return model_config.model_name
        return ""
    
    def is_model_enabled(self, model_type: ModelType) -> bool:
        """检查模型是否启用"""
        return self.config.is_model_enabled(model_type)
