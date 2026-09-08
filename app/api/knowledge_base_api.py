"""知识库管理API路由。"""

from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

from ..core import BaseException, get_logger
from ..services.knowledge_base_service import KnowledgeBaseService

logger = get_logger(__name__)

router = APIRouter(prefix="/api/knowledge-base", tags=["知识库管理"])

# 单批次最多上传文件数，防止一次请求拖垮解析队列
MAX_FILES_PER_BATCH = 20


@router.post("/upload", summary="上传文档到知识库")
async def upload_documents(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(..., description="支持 pdf/txt/md/markdown/doc/docx/xls/xlsx"),
):
    """接收上传文件：落盘并创建 pending 记录后立即返回，解析入库在后台异步进行。

    前端可通过轮询文档列表观察状态流转：pending → processing → completed/failed。
    """
    if len(files) > MAX_FILES_PER_BATCH:
        raise HTTPException(status_code=400, detail=f"单批次最多上传 {MAX_FILES_PER_BATCH} 个文件")

    try:
        payload = [(f.filename or "unnamed", await f.read()) for f in files]
        documents = KnowledgeBaseService.save_uploads(payload)
        background_tasks.add_task(
            KnowledgeBaseService.ingest_documents,
            [d["id"] for d in documents],
        )
        return {
            "status": "success",
            "data": documents,
            "message": f"已接收 {len(documents)} 个文件，后台解析入库中",
        }
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"上传文档失败: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/documents", summary="获取文档列表")
async def get_documents(
    status: Optional[str] = Query(None, description="文档状态过滤"),
    limit: int = Query(50, ge=1, le=100, description="返回数量"),
    offset: int = Query(0, ge=0, description="偏移量"),
):
    """获取知识库文档列表。"""
    try:
        documents = KnowledgeBaseService.get_documents(
            status=status,
            limit=limit,
            offset=offset,
        )
        return {"status": "success", "data": documents}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"获取文档列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents/{document_id}", summary="获取文档详情")
async def get_document(document_id: int):
    """获取文档详情。"""
    try:
        document = KnowledgeBaseService.get_document(document_id)
        return {"status": "success", "data": document}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"获取文档详情失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{document_id}", summary="删除文档")
async def delete_document(document_id: int):
    """删除文档。"""
    try:
        KnowledgeBaseService.delete_document(document_id)
        return {"status": "success", "message": "文档已删除"}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"删除文档失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics", summary="获取知识库统计")
async def get_statistics():
    """获取知识库统计数据。"""
    try:
        stats = KnowledgeBaseService.get_statistics()
        return {"status": "success", "data": stats}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"获取知识库统计失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
