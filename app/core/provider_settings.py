"""LLM 提供商解析（OpenAI 兼容接口）。

统一「模型切换」的运行时来源：
- `AI_PROVIDER` 环境变量选择提供商；
- 每个提供商通过 `{PREFIX}_TEXT_URL` / `{PREFIX}_TEXT_KEY` / `{PREFIX}_TEXT_MODEL`
  （或对应简化名）环境变量配置，缺省 URL 时回退到各提供商官方兼容端点；
- chat / rag_chat / model_api / translate 工具共用此处，
  保证 `/api/models/switch` 切换后所有调用路径行为一致。

所有提供商均按 OpenAI 兼容协议（`POST {base}/v1/chat/completions`）调用。
"""

import os
from typing import Dict, Optional

# 提供商默认值：default_url 为空表示必须由环境变量显式给出。
PROVIDER_DEFAULTS: Dict[str, Dict[str, str]] = {
    "company_internal": {
        "url_env": "COMPANY_TEXT_URL",
        "key_env": "COMPANY_TEXT_KEY",
        "model_env": "COMPANY_TEXT_MODEL",
        "default_url": "http://1.194.201.134:50178",
        "default_model": "Qwen3-32B-FP8",
    },
    "public": {
        "url_env": "PUBLIC_TEXT_URL",
        "key_env": "PUBLIC_TEXT_KEY",
        "model_env": "PUBLIC_TEXT_MODEL",
        # 阿里云百炼 DashScope 的 OpenAI 兼容端点
        "default_url": "https://dashscope.aliyuncs.com/compatible-mode",
        "default_model": "qwen-turbo",
    },
    "deepseek": {
        "url_env": "DEEPSEEK_URL",
        "key_env": "DEEPSEEK_KEY",
        "model_env": "DEEPSEEK_MODEL",
        "default_url": "https://api.deepseek.com",
        "default_model": "deepseek-chat",
    },
    "mimo": {
        "url_env": "MIMO_URL",
        "key_env": "MIMO_KEY",
        "model_env": "MIMO_MODEL",
        "default_url": "",
        "default_model": "mimo-chat",
    },
    "openai": {
        "url_env": "OPENAI_URL",
        "key_env": "OPENAI_KEY",
        "model_env": "OPENAI_MODEL",
        "default_url": "https://api.openai.com",
        "default_model": "gpt-3.5-turbo",
    },
}

DEFAULT_PROVIDER = "company_internal"


def current_provider() -> str:
    """返回当前生效的提供商（非法值回退默认）。"""
    provider = os.getenv("AI_PROVIDER", DEFAULT_PROVIDER)
    return provider if provider in PROVIDER_DEFAULTS else DEFAULT_PROVIDER


def text_settings(provider: Optional[str] = None) -> Dict[str, str]:
    """解析指定（或当前）提供商的文本模型连接配置。

    Returns:
        {"provider", "base", "key", "model", "available"}
        - base: OpenAI 兼容服务根地址（不含 /v1）
        - available: 是否已具备发起调用的最小配置
    """
    provider = provider or current_provider()
    spec = PROVIDER_DEFAULTS.get(provider)
    if spec is None:
        return {"provider": provider, "base": "", "key": "", "model": "", "available": False}

    base = os.getenv(spec["url_env"], spec["default_url"]).rstrip("/")
    key = os.getenv(spec["key_env"], "")
    model = os.getenv(spec["model_env"], spec["default_model"])

    # 内网按地址判断可用（走内网鉴权可能免 key）；公网一律要求 API Key
    available = bool(base) if provider == "company_internal" else bool(base and key)
    return {"provider": provider, "base": base, "key": key, "model": model, "available": available}


# 视觉模型缺省端点：DashScope 兼容模式的 qwen-vl-max 是公网最常用的视觉模型
VISION_DEFAULT_URL = "https://dashscope.aliyuncs.com/compatible-mode"
VISION_DEFAULT_MODEL = "qwen-vl-max"

# 提供商 → MULTIMODAL 环境变量前缀（与 config/config.yaml 的命名约定一致）
_PROVIDER_ENV_PREFIX = {
    "company_internal": "COMPANY",
    "public": "PUBLIC",
    "deepseek": "DEEPSEEK",
    "mimo": "MIMO",
    "openai": "OPENAI",
}


def vision_settings(provider: Optional[str] = None) -> Dict[str, str]:
    """解析视觉（多模态）模型连接配置。

    解析优先级（与文本配置保持同一套命名约定）：
    1. 全局 `VISION_URL` / `VISION_KEY` / `VISION_MODEL`
    2. 当前提供商的 `{PREFIX}_MULTIMODAL_URL` / `{PREFIX}_MULTIMODAL_KEY` / `{PREFIX}_MULTIMODAL_MODEL`
       （company_internal 对应 config.yaml 里已有的 `COMPANY_MULTIMODAL_*`）
    3. DashScope 兼容端点 + qwen-vl-max 缺省值

    可用性判断同 text_settings：内网按地址即可，公网要求 API Key。

    Returns:
        {"provider", "base", "key", "model", "available"}，含义同 text_settings
    """
    provider = provider or current_provider()
    prefix = _PROVIDER_ENV_PREFIX.get(provider, provider.upper())

    explicit_base = os.getenv("VISION_URL") or os.getenv(f"{prefix}_MULTIMODAL_URL", "")
    base = (explicit_base or VISION_DEFAULT_URL).rstrip("/")
    key = os.getenv("VISION_KEY") or os.getenv(f"{prefix}_MULTIMODAL_KEY", "")
    model = os.getenv("VISION_MODEL") or os.getenv(f"{prefix}_MULTIMODAL_MODEL", "") or VISION_DEFAULT_MODEL

    # 内网「免 key 按地址可用」仅适用于显式配置的内网地址；
    # 回落到公网缺省端点时必须持有 API Key，否则调用必然 401
    available = bool(key) or (provider == "company_internal" and bool(explicit_base))
    return {"provider": provider, "base": base, "key": key, "model": model, "available": available}
