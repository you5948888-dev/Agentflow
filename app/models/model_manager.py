"""模型管理器 (借鉴Ollama)"""

import os
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class ModelInfo:
    """模型信息"""
    name: str                           # 模型名称
    provider: str                       # 提供商
    size: str = ""                      # 模型大小
    description: str = ""               # 描述
    parameters: Dict[str, Any] = field(default_factory=dict)  # 参数
    status: str = "available"           # 状态


class ModelManager:
    """模型管理器 (借鉴Ollama)
    
    功能：
    1. 模型注册和发现
    2. 模型切换
    3. 模型配置
    4. 模型状态管理
    """
    
    def __init__(self):
        self.models: Dict[str, ModelInfo] = {}
        self.current_model: Optional[str] = None
        self._register_default_models()
    
    def _register_default_models(self):
        """注册默认模型"""
        default_models = [
            ModelInfo(
                name="Qwen3-32B-FP8",
                provider="company_internal",
                description="通义千问32B模型",
                parameters={"max_tokens": 2048, "temperature": 0.7},
            ),
            ModelInfo(
                name="deepseek-chat",
                provider="deepseek",
                description="DeepSeek对话模型",
                parameters={"max_tokens": 4096, "temperature": 0.7},
            ),
            ModelInfo(
                name="qwen-turbo",
                provider="public",
                description="通义千问Turbo模型",
                parameters={"max_tokens": 2048, "temperature": 0.7},
            ),
            ModelInfo(
                name="gpt-3.5-turbo",
                provider="openai",
                description="GPT-3.5 Turbo模型",
                parameters={"max_tokens": 4096, "temperature": 0.7},
            ),
        ]
        
        for model in default_models:
            self.models[model.name] = model
    
    def register_model(self, model: ModelInfo):
        """注册模型"""
        self.models[model.name] = model
    
    def unregister_model(self, name: str):
        """注销模型"""
        if name in self.models:
            del self.models[name]
            if self.current_model == name:
                self.current_model = None
    
    def get_model(self, name: str) -> Optional[ModelInfo]:
        """获取模型信息"""
        return self.models.get(name)
    
    def list_models(self, provider: str = None) -> List[ModelInfo]:
        """列出模型"""
        if provider:
            return [m for m in self.models.values() if m.provider == provider]
        return list(self.models.values())
    
    def set_current_model(self, name: str):
        """设置当前模型"""
        if name not in self.models:
            from ..exceptions import ModelNotFoundError
            raise ModelNotFoundError(name)
        self.current_model = name
    
    def get_current_model(self) -> Optional[ModelInfo]:
        """获取当前模型"""
        if self.current_model:
            return self.models.get(self.current_model)
        return None
    
    def get_current_model_name(self) -> str:
        """获取当前模型名称"""
        return self.current_model or ""
    
    def get_model_parameters(self, name: str = None) -> Dict[str, Any]:
        """获取模型参数"""
        model_name = name or self.current_model
        if model_name and model_name in self.models:
            return self.models[model_name].parameters
        return {}


# 全局模型管理器
_model_manager = None


def get_model_manager() -> ModelManager:
    """获取全局模型管理器"""
    global _model_manager
    if _model_manager is None:
        _model_manager = ModelManager()
    return _model_manager
