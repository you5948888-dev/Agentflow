"""AI 对话 API（OpenAI 兼容接口，多提供商）。

说明：
- 提供商由 `AI_PROVIDER` 决定，连接配置统一走 `app.core.provider_settings`，
  与 `/api/models/switch`、翻译工具、RAG 问答共用同一解析逻辑。
- 内网 vLLM 必须使用服务端真实暴露的模型名（而非 .env 里手写、可能对不上的名字），
  因此会先请求 `/v1/models` 拿到真实模型 id 并缓存；缓存按提供商隔离，切换后自动失效。
- 用 httpx 做异步请求（openai 包未安装，仅依赖 FastAPI 自带的 httpx）。
"""

from typing import Dict, List, Optional

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from ..core import BaseException
from ..core.provider_settings import current_provider, text_settings

router = APIRouter(prefix="/api/chat", tags=["AI 对话"])

TIMEOUT = httpx.Timeout(connect=8.0, read=300.0, write=30.0, pool=8.0)

# 服务端真实模型列表缓存：按提供商隔离，切换 AI_PROVIDER 后自动重新拉取
_served_models_cache: Dict[str, List[str]] = {}


def served_models(provider: Optional[str] = None) -> List[str]:
    """获取服务端真实可用的模型 id 列表（按提供商缓存）。"""
    settings = text_settings(provider)
    key = settings["provider"]
    if key in _served_models_cache:
        return _served_models_cache[key]
    try:
        resp = httpx.get(
            f"{settings['base']}/v1/models",
            headers={"Authorization": f"Bearer {settings['key']}"},
            timeout=8.0,
        )
        resp.raise_for_status()
        ids = [m["id"] for m in resp.json().get("data", [])]
        _served_models_cache[key] = ids or [settings["model"]]
    except Exception:
        _served_models_cache[key] = [settings["model"]]
    return _served_models_cache[key]


def resolve_model(requested: Optional[str] = None, provider: Optional[str] = None) -> str:
    """优先用请求指定的模型，否则用配置的名字，都不匹配则退回服务端真实模型。"""
    settings = text_settings(provider)
    ids = served_models(provider)
    if requested and requested in ids:
        return requested
    if settings["model"] in ids:
        return settings["model"]
    return ids[0]


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2048


def _payload(req: ChatRequest, model: str) -> dict:
    return {
        "model": model,
        "messages": [m.model_dump() for m in req.messages],
        "temperature": req.temperature,
        "max_tokens": req.max_tokens,
        "stream": False,
    }


def _check_available(settings: Dict[str, str]) -> None:
    """提供商配置不完整时直接报 400，避免打到空地址。"""
    if not settings["available"]:
        raise HTTPException(
            status_code=400,
            detail=f"提供商 {settings['provider']} 未完整配置，请在 .env 中补齐 URL/KEY 后重试",
        )


@router.get("/models")
async def get_models():
    """返回当前提供商可用的模型列表及实际选中的模型。"""
    settings = text_settings()
    ids = served_models()
    return {
        "provider": current_provider(),
        "base_url": settings["base"],
        "available": ids,
        "current": resolve_model(),
        "env_model": settings["model"],
    }


@router.post("")
async def chat(req: ChatRequest):
    """非流式对话，返回完整回复。"""
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages 不能为空")
    settings = text_settings()
    _check_available(settings)
    model = resolve_model(req.model)
    headers = {"Authorization": f"Bearer {settings['key']}"}
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            resp = await client.post(
                f"{settings['base']}/v1/chat/completions",
                json=_payload(req, model),
                headers=headers,
            )
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        return {"reply": content, "model": model, "provider": settings["provider"], "usage": data.get("usage", {})}
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"模型服务返回 {e.response.status_code}: {e.response.text[:300]}")
    except BaseException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"连接模型服务失败: {e}")


@router.post("/stream")
async def chat_stream(req: ChatRequest):
    """流式对话，返回 SSE 文本片段。"""
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages 不能为空")
    settings = text_settings()
    _check_available(settings)
    model = resolve_model(req.model)
    headers = {"Authorization": f"Bearer {settings['key']}"}
    payload = _payload(req, model)
    payload["stream"] = True

    async def event_gen():
        # 先返回一个元信息行，前端可用它来展示模型名等
        yield f"data: {json_dumps({'type': 'meta', 'model': model, 'provider': settings['provider']})}\n\n"
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                async with client.stream(
                    "POST",
                    f"{settings['base']}/v1/chat/completions",
                    json=payload,
                    headers=headers,
                ) as resp:
                    if resp.status_code != 200:
                        body = await resp.aread()
                        yield f"data: {json_dumps({'type': 'error', 'detail': body[:500].decode(errors='ignore')})}\n\n"
                        return
                    async for line in resp.aiter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        chunk = line[len("data:") :].strip()
                        if chunk == "[DONE]":
                            break
                        yield f"data: {chunk}\n\n"
        except Exception as e:
            yield f"data: {json_dumps({'type': 'error', 'detail': str(e)})}\n\n"
        finally:
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def json_dumps(obj) -> str:
    import json

    return json.dumps(obj, ensure_ascii=False)
