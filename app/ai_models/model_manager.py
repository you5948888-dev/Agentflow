"""AI模型管理器"""

from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

from .providers import CompanyInternalProvider, OpenAIProvider, PublicProvider
from .types import ModelConfig, ModelType, ProviderConfig


class ModelManager:
    """AI模型管理器"""

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.providers = {}
        self.current_provider = None
        self.config = {}

        # 加载配置
        self._load_config()

        # 初始化提供商
        self._init_providers()

    def _load_config(self) -> None:
        """加载配置文件"""
        try:
            config_file = Path(self.config_path)
            if config_file.exists():
                with open(config_file, "r", encoding="utf-8") as f:
                    self.config = yaml.safe_load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            self.config = {}

    def _init_providers(self) -> None:
        """初始化提供商"""
        ai_models_config = self.config.get("ai_models", {})
        providers_config = ai_models_config.get("providers", {})

        # 初始化公司内网提供商
        if "company_internal" in providers_config:
            provider_config = self._create_provider_config(providers_config["company_internal"])
            self.providers["company_internal"] = CompanyInternalProvider(provider_config)

        # 初始化公网提供商
        if "public" in providers_config:
            provider_config = self._create_provider_config(providers_config["public"])
            self.providers["public"] = PublicProvider(provider_config)

        # 初始化OpenAI提供商
        if "openai" in providers_config:
            provider_config = self._create_provider_config(providers_config["openai"])
            self.providers["openai"] = OpenAIProvider(provider_config)

        # 设置当前提供商
        defaults_config = ai_models_config.get("defaults", {})
        current_provider = defaults_config.get("current_provider", "company_internal")
        self.current_provider = self.providers.get(current_provider)

    def _create_provider_config(self, provider_data: Dict[str, Any]) -> ProviderConfig:
        """创建提供商配置"""
        models = {}
        models_data = provider_data.get("models", {})

        for model_type_str, model_data in models_data.items():
            try:
                model_type = ModelType(model_type_str)
                model_config = ModelConfig.from_dict(model_data)
                models[model_type] = model_config
            except ValueError:
                continue

        return ProviderConfig(
            name=provider_data.get("name", ""),
            description=provider_data.get("description", ""),
            models=models,
        )

    def get_provider(self, provider_name: str = None):
        """获取提供商"""
        if provider_name:
            return self.providers.get(provider_name)
        return self.current_provider

    def get_model_config(self, model_type: ModelType, provider_name: str = None) -> Optional[ModelConfig]:
        """获取模型配置"""
        provider = self.get_provider(provider_name)
        if provider:
            return provider.get_model_config(model_type)
        return None

    def get_model_url(self, model_type: ModelType, provider_name: str = None) -> str:
        """获取模型URL"""
        model_config = self.get_model_config(model_type, provider_name)
        if model_config:
            return model_config.url
        return ""

    def get_model_name(self, model_type: ModelType, provider_name: str = None) -> str:
        """获取模型名称"""
        model_config = self.get_model_config(model_type, provider_name)
        if model_config:
            return model_config.model_name
        return ""

    def is_model_available(self, model_type: ModelType, provider_name: str = None) -> bool:
        """检查模型是否可用"""
        provider = self.get_provider(provider_name)
        if provider:
            return provider.is_model_enabled(model_type)
        return False

    def switch_provider(self, provider_name: str) -> bool:
        """切换提供商"""
        if provider_name in self.providers:
            self.current_provider = self.providers[provider_name]
            return True
        return False

    def list_providers(self) -> List[Dict[str, Any]]:
        """列出所有提供商"""
        providers_list = []
        for name, provider in self.providers.items():
            providers_list.append(
                {
                    "name": name,
                    "description": provider.config.description,
                    "available": provider.is_available(),
                    "models": {
                        model_type.value: {
                            "enabled": provider.is_model_enabled(model_type),
                            "model_name": provider.get_model_name(model_type),
                        }
                        for model_type in ModelType
                    },
                }
            )
        return providers_list

    def list_models(self, provider_name: str = None) -> List[Dict[str, Any]]:
        """列出所有模型"""
        provider = self.get_provider(provider_name)
        if not provider:
            return []

        models_list = []
        for model_type in ModelType:
            model_config = provider.get_model_config(model_type)
            if model_config:
                models_list.append(
                    {
                        "type": model_type.value,
                        "model_name": model_config.model_name,
                        "url": model_config.url,
                        "enabled": model_config.enabled,
                        "description": model_config.description,
                    }
                )

        return models_list

    def get_current_provider_name(self) -> str:
        """获取当前提供商名称"""
        if self.current_provider:
            for name, provider in self.providers.items():
                if provider == self.current_provider:
                    return name
        return ""


# 全局模型管理器实例
_model_manager = None


def get_model_manager() -> ModelManager:
    """获取模型管理器实例"""
    global _model_manager
    if _model_manager is None:
        _model_manager = ModelManager()
    return _model_manager
