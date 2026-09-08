"""AI 对话 API（直连公司内网 OpenAI 兼容接口）。

说明：
- 文本服务是 vLLM，OpenAI 兼容路径在 `/v1`，鉴权用 Bearer Token。
- vLLM 必须使用服务端真实暴露的模型名（而非 .env 里手写、可能对不上的名字），
  因此这里会先请求 `/v1/models` 拿到真实模型 id 并缓存，避免因模型名不符而报错。
- 用 httpx 做异步请求（openai 包未安装，仅依赖 FastAPI 自带的 httpx）。
"""

import os
from typing import List, Optional

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

router = APIRouter(prefix="/api/chat", tags=["AI 对话"])

TEXT_BASE = os.getenv("COMPANY_TEXT_URL", "http://1.194.201.134:50178").rstrip("/")
API_KEY = os.getenv("COMPANY_TEXT_KEY", "")
ENV_MODEL = os.getenv("COMPANY_TEXT_MODEL", "Qwen3-32B-FP8")

TIMEOUT = httpx.Timeout(connect=8.0, read=300.0, write=30.0, pool=8.0)

_served_models_cache: Optional[List[str]] = None


def served_models() -> List[str]:
    """获取服务端真实可用的模型 id 列表（带缓存）。"""
    global _served_models_cache
    if _served_models_cache:
        return _served_models_cache
    try:
        resp = httpx.get(
            f"{TEXT_BASE}/v1/models",
            headers={"Authorization": f"Bearer {API_KEY}"},
            timeout=8.0,
        )
        resp.raise_for_status()
        ids = [m["id"] for m in resp.json().get("data", [])]
        _served_models_cache = ids or [ENV_MODEL]
    except Exception:
        _served_models_cache = [ENV_MODEL]
    return _served_models_cache


def resolve_model(requested: Optional[str] = None) -> str:
    """优先用请求指定的模型，否则用 .env 里的名字，都不匹配则退回服务端真实模型。"""
    ids = served_models()
    if requested and requested in ids:
        return requested
    if ENV_MODEL in ids:
        return ENV_MODEL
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


@router.get("/models")
async def get_models():
    """返回当前内网文本服务可用的模型列表及实际选中的模型。"""
    ids = served_models()
    return {
        "base_url": TEXT_BASE,
        "available": ids,
        "current": resolve_model(),
        "env_model": ENV_MODEL,
    }


@router.post("")
async def chat(req: ChatRequest):
    """非流式对话，返回完整回复。"""
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages 不能为空")
    model = resolve_model(req.model)
    headers = {"Authorization": f"Bearer {API_KEY}"}
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            resp = await client.post(
                f"{TEXT_BASE}/v1/chat/completions",
                json=_payload(req, model),
                headers=headers,
            )
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        return {"reply": content, "model": model, "usage": data.get("usage", {})}
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"模型服务返回 {e.response.status_code}: {e.response.text[:300]}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"连接模型服务失败: {e}")


@router.post("/stream")
async def chat_stream(req: ChatRequest):
    """流式对话，返回 SSE 文本片段。"""
    if not req.messages:
        raise HTTPException(status_code=400, detail="messages 不能为空")
    model = resolve_model(req.model)
    headers = {"Authorization": f"Bearer {API_KEY}"}
    payload = _payload(req, model)
    payload["stream"] = True

    async def event_gen():
        # 先返回一个元信息行，前端可用它来展示模型名等
        yield f"data: {json_dumps({'type': 'meta', 'model': model})}\n\n"
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                async with client.stream(
                    "POST",
                    f"{TEXT_BASE}/v1/chat/completions",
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
