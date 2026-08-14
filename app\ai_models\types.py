"""AI模型类型定义"""

from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass


class ModelType(Enum):
    """模型类型枚举"""
    MULTIMODAL = "multimodal"  # 多模态模型
    TEXT = "text"  # 文本模型
    EMBEDDING = "embedding"  # 向量模型
    EMBEDDING_SPARSE = "embedding_sparse"  # 稀疏向量模型


@dataclass
class ModelConfig:
    """模型配置"""
    url: str
    model_name: str
    api_key: Optional[str] = None
    enabled: bool = True
    description: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "url": self.url,
            "model_name": self.model_name,
            "api_key": self.api_key,
            "enabled": self.enabled,
            "description": self.description,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ModelConfig':
        """从字典创建"""
        return cls(
            url=data.get("url", ""),
            model_name=data.get("model_name", ""),
            api_key=data.get("api_key"),
            enabled=data.get("enabled", True),
            description=data.get("description", ""),
        )


@dataclass
class ProviderConfig:
    """提供商配置"""
    name: str
    description: str
    models: Dict[ModelType, ModelConfig]
    
    def get_model(self, model_type: ModelType) -> Optional[ModelConfig]:
        """获取指定类型的模型配置"""
        return self.models.get(model_type)
    
    def is_model_enabled(self, model_type: ModelType) -> bool:
        """检查指定类型的模型是否启用"""
        model = self.get_model(model_type)
        return model is not None and model.enabled
