"""模型选择API"""

import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

load_dotenv()

router = APIRouter(prefix="/api/models", tags=["模型管理"])


class ModelProvider(BaseModel):
    """模型提供商"""

    id: str
    name: str
    description: str
    available: bool


class SwitchRequest(BaseModel):
    """切换请求"""

    provider: str


class ModelInfo(BaseModel):
    """模型信息"""

    current_provider: str
    providers: List[ModelProvider]


# 提供商配置
PROVIDERS = {
    "company_internal": {
        "name": "公司内网",
        "description": "速度快、免费，需要内网环境",
    },
    "public": {
        "name": "公网API",
        "description": "随时随地可用，需要付费",
    },
    "deepseek": {
        "name": "DeepSeek",
        "description": "性价比高，推理能力强",
    },
    "mimo": {
        "name": "MiMo",
        "description": "小米大模型，国产自主研发",
    },
    "openai": {
        "name": "OpenAI",
        "description": "国际标准，社区支持好",
    },
}


def get_current_provider() -> str:
    """获取当前提供商"""
    return os.getenv("AI_PROVIDER", "company_internal")


def get_provider_config(provider: str) -> Dict[str, Any]:
    """获取提供商配置"""
    if provider == "company_internal":
        return {
            "text_url": os.getenv("COMPANY_TEXT_URL"),
            "text_key": os.getenv("COMPANY_TEXT_KEY"),
            "text_model": os.getenv("COMPANY_TEXT_MODEL"),
            "embed_url": os.getenv("COMPANY_EMBED_URL"),
            "embed_model": os.getenv("COMPANY_EMBED_MODEL"),
        }
    elif provider == "public":
        return {
            "text_url": os.getenv("PUBLIC_TEXT_URL"),
            "text_key": os.getenv("PUBLIC_TEXT_KEY"),
            "text_model": os.getenv("PUBLIC_TEXT_MODEL"),
            "embed_url": os.getenv("PUBLIC_EMBED_URL"),
            "embed_key": os.getenv("PUBLIC_EMBED_KEY"),
            "embed_model": os.getenv("PUBLIC_EMBED_MODEL"),
        }
    elif provider == "deepseek":
        return {
            "text_url": os.getenv("DEEPSEEK_URL"),
            "text_key": os.getenv("DEEPSEEK_KEY"),
            "text_model": os.getenv("DEEPSEEK_MODEL"),
        }
    elif provider == "mimo":
        return {
            "text_url": os.getenv("MIMO_URL"),
            "text_key": os.getenv("MIMO_KEY"),
            "text_model": os.getenv("MIMO_MODEL"),
        }
    elif provider == "openai":
        return {
            "text_url": os.getenv("OPENAI_URL"),
            "text_key": os.getenv("OPENAI_KEY"),
            "text_model": os.getenv("OPENAI_MODEL"),
        }
    return {}


def check_provider_available(provider: str) -> bool:
    """检查提供商是否可用"""
    config = get_provider_config(provider)

    # 公司内网检查URL
    if provider == "company_internal":
        return bool(config.get("text_url"))

    # 其他提供商检查API Key
    return bool(config.get("text_key"))


@router.get("/current", response_model=ModelInfo)
async def get_current_model():
    """获取当前模型配置"""
    current = get_current_provider()

    providers = []
    for pid, pinfo in PROVIDERS.items():
        providers.append(
            ModelProvider(
                id=pid,
                name=pinfo["name"],
                description=pinfo["description"],
                available=check_provider_available(pid),
            )
        )

    return ModelInfo(
        current_provider=current,
        providers=providers,
    )


@router.post("/switch")
async def switch_model(request: SwitchRequest):
    """切换模型提供商"""
    provider = request.provider

    if provider not in PROVIDERS:
        raise HTTPException(status_code=400, detail=f"未知的提供商: {provider}")

    # 检查是否可用
    if not check_provider_available(provider):
        raise HTTPException(status_code=400, detail=f"提供商 {provider} 未配置，请在 .env 文件中配置")

    # 更新环境变量
    os.environ["AI_PROVIDER"] = provider

    # 获取配置
    config = get_provider_config(provider)

    return {
        "success": True,
        "provider": provider,
        "provider_name": PROVIDERS[provider]["name"],
        "config": {
            "text_model": config.get("text_model"),
            "text_url": config.get("text_url"),
        },
    }


@router.get("/list")
async def list_models():
    """列出所有可用模型"""
    current = get_current_provider()
    config = get_provider_config(current)

    return {
        "current_provider": current,
        "provider_name": PROVIDERS.get(current, {}).get("name", current),
        "config": config,
    }
