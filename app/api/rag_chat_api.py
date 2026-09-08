"""RAG 流式问答接口（对应 API 文档「三、问答接口」）。

文档约定的端点：
- POST /chat/stream  —— 流式问答，SSE 输出检索来源与回答分块
- POST /chat/answer   —— 非流式问答（便利接口）

请求体（文档 3.1）：
{
  "query": "人工智能专业毕业学分要求是什么？",
  "conversation_id": 1,
  "options": {"search_type":"hybrid","top_k":6,"multi_query":true,"hyde":true,"rerank":true}
}

检索策略：优先读本地 Chroma 向量库（若已建索引且可用）；否则从 DB 文档内容构建 BM25
索引做混合检索，保证没有向量索引时依然可用。
"""

import json
import os
import time
from typing import Any, Dict, List, Optional

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from ..core import BaseException, get_logger
from ..core.database import DatabaseFactory
from ..models import Document

logger = get_logger("rag_chat")

router = APIRouter(prefix="/chat", tags=["RAG 问答"])

# 复用聊天模型的真实模型名解析逻辑与提供商解析（切换 AI_PROVIDER 后自动生效）
from ..core.provider_settings import text_settings
from .chat_api import TIMEOUT, resolve_model

# 从文档 1.1 配置的向量模型地址（若未配置则忽略向量检索）
EMBEDDING_API = os.getenv("COMPANY_EMBED_URL", "")


class RAGOptions(BaseModel):
    """RAG 检索选项。"""

    search_type: str = Field("hybrid", description="hybrid/vector/bm25")
    top_k: int = Field(6, ge=1, le=30)
    multi_query: bool = False
    hyde: bool = False
    rerank: bool = False


class RAGQueryRequest(BaseModel):
    """RAG 问答请求。"""

    query: str = Field(..., description="用户问题")
    conversation_id: Optional[int] = None
    options: RAGOptions = Field(default_factory=RAGOptions)


# ========== 检索 ==========


def _kb_corpus() -> List[dict]:
    """从 DB 文档内容构建检索语料（含来源文件名）。"""
    try:
        with DatabaseFactory.session_scope() as session:
            docs = (
                session.query(Document)
                .filter(
                    Document.content.isnot(None),
                    Document.status.in_(["completed", "processing"]),
                )
                .limit(200)
                .all()
            )
    except Exception:
        return []

    corpus = []
    for doc in docs:
        chunks = doc.chunk_count or 0
        content = doc.content or ""
        if chunks > 0 and len(content) > 20:
            corpus.append({"id": f"doc_{doc.id}", "source": doc.file_name, "content": content})
    return corpus


def _retrieve(query: str, options: RAGOptions) -> List[dict]:
    """执行检索，返回 [(content, source, score), ...]。"""
    # 1) 优先使用本地 Chroma 向量库
    vector_hits = _vector_search(query, options.top_k)
    if vector_hits:
        return vector_hits

    # 2) 回退：BM25 混合检索（基于 DB 语料，纯 Python，无需向量模型）
    return _bm25_search(query, options.top_k)


def _vector_search(query: str, top_k: int) -> List[dict]:
    """尝试从 Chroma 向量库检索，失败/无索引时返回空列表。"""
    if not EMBEDDING_API:
        return []
    try:
        from ..rag.indexing import get_vectorstore

        vs = get_vectorstore()
        hits = vs.similarity_search_with_score(query, k=top_k)
        results = []
        for doc, score in hits:
            meta = doc.metadata or {}
            source = meta.get("source_file") or meta.get("file_path") or doc.metadata.get("drug_id", "")
            results.append(
                {
                    "content": doc.page_content,
                    "source": str(source)[-60:],
                    "score": round(float(score), 4),
                }
            )
        return results
    except Exception as e:
        logger.debug(f"向量检索不可用，降级 BM25: {e}")
        return []


def _bm25_search(query: str, top_k: int) -> List[dict]:
    """基于 DB 语料的混合检索（BM25 + 词重叠），保证无向量环境仍可用。"""
    from ..retrieval.advanced_retriever import HybridRetriever

    corpus = _kb_corpus()
    if not corpus:
        return []

    retriever = HybridRetriever()
    retriever.build_index([(c["id"], c["content"]) for c in corpus])

    results = retriever.search(query, top_k=top_k)
    out = []
    id_idx = {c["id"]: c for c in corpus}
    for r in results:
        src = id_idx.get(r.source, {}).get("source", "")
        out.append({"content": r.content, "source": src, "score": round(r.score, 4)})
    return out


# ========== 流式应答 ==========


def _system_prompt(contexts: List[dict]) -> str:
    """构造系统提示词，注入检索上下文与来源。"""
    if not contexts:
        return "你是一个专业的智能问答助手，请如实、简洁地回答用户问题。如果不知道答案，请明确说明。"
    ctx_text = "\n\n".join(f"[来源 {i + 1}] {c['content'][:600]}" for i, c in enumerate(contexts))
    sources = "、".join({c["source"] for c in contexts if c["source"]}) or "知识库"
    return (
        "你是 AgentFlow 智能问答助手。请严格依据以下知识库上下文回答用户问题；"
        "如果上下文不足以完全回答，请基于上下文作答并说明。回答时保持准确、条理清晰。\n\n"
        f"【知识库上下文】\n{ctx_text}\n\n"
        f"【本次检索来源】{sources}\n"
        "回答完毕请换行给出：※来源：<文件名>"
    )


def _json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)


@router.post("/stream")
async def rag_stream(req: RAGQueryRequest):
    """流式 RAG 问答，SSE 输出：检索来源事件 + 回答分块 + 完成标记。"""
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="query 不能为空")

    try:
        contexts = _retrieve(req.query, req.options)
    except Exception as e:
        logger.error(f"检索失败: {e}")
        contexts = []

    settings = text_settings()
    if not settings["available"]:
        raise HTTPException(
            status_code=400,
            detail=f"提供商 {settings['provider']} 未完整配置，请在 .env 中补齐 URL/KEY 后重试",
        )
    model = resolve_model()
    headers = {"Authorization": f"Bearer {settings['key']}"}
    messages = [
        {"role": "system", "content": _system_prompt(contexts)},
        {"role": "user", "content": req.query},
    ]
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.4,
        "max_tokens": 2048,
        "stream": True,
    }

    async def event_gen():
        yield f"data: {_json({'type': 'meta', 'model': model, 'sources': [c.get('source') for c in contexts[:6]]})}\n\n"
        # 检索来源事件
        if contexts:
            yield f"data: {_json({'type': 'retrieval', 'count': len(contexts), 'sources': contexts[:6]})}\n\n"

        try:
            started = time.time()
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                async with client.stream(
                    "POST",
                    f"{settings['base']}/v1/chat/completions",
                    json=payload,
                    headers=headers,
                ) as resp:
                    if resp.status_code != 200:
                        body = await resp.aread()
                        yield f"data: {_json({'type': 'error', 'detail': body[:400].decode(errors='ignore')})}\n\n"
                        return
                    async for line in resp.aiter_lines():
                        if not line or not line.startswith("data:"):
                            continue
                        chunk = line[len("data:") :].strip()
                        if chunk == "[DONE]":
                            break
                        yield f"data: {chunk}\n\n"
            yield f"data: {_json({'type': 'done', 'time_ms': int((time.time() - started) * 1000)})}\n\n"
        except Exception as e:
            yield f"data: {_json({'type': 'error', 'detail': str(e)})}\n\n"
        finally:
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/answer")
async def rag_answer(req: RAGQueryRequest):
    """非流式 RAG 问答，返回完整回答与检索来源。"""
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="query 不能为空")

    try:
        contexts = _retrieve(req.query, req.options)
    except Exception:
        contexts = []

    settings = text_settings()
    if not settings["available"]:
        raise HTTPException(
            status_code=400,
            detail=f"提供商 {settings['provider']} 未完整配置，请在 .env 中补齐 URL/KEY 后重试",
        )
    model = resolve_model()
    headers = {"Authorization": f"Bearer {settings['key']}"}
    messages = [
        {"role": "system", "content": _system_prompt(contexts)},
        {"role": "user", "content": req.query},
    ]
    payload = {
        k: v
        for k, v in {
            "model": model,
            "messages": messages,
            "temperature": 0.4,
            "max_tokens": 2048,
            "stream": False,
        }.items()
    }

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            resp = await client.post(f"{settings['base']}/v1/chat/completions", json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]
        return {
            "status": "success",
            "data": {
                "answer": content,
                "model": model,
                "sources": [c.get("source") for c in contexts[:6]],
                "retrieval_count": len(contexts),
                "usage": data.get("usage", {}),
            },
        }
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"模型服务返回 {e.response.status_code}: {e.response.text[:300]}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"连接模型服务失败: {e}")
