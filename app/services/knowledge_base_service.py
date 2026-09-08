"""知识库管理服务模块。

提供知识库管理功能：
- 文档上传（落盘 + 异步解析入库）
- 文档列表
- 文档详情
- 文档删除
- 重建索引
"""

import json
import uuid
from pathlib import Path
from typing import List, Optional, Tuple

from ..core import BaseException, ConfigFactory, ErrorCode, ExceptionFactory, get_logger
from ..core.database import DatabaseFactory
from ..models import Document

logger = get_logger(__name__)

# 单文件上传上限 50MB：防止超大文件拖垮解析与向量入库
MAX_UPLOAD_SIZE = 50 * 1024 * 1024


class KnowledgeBaseService:
    """知识库管理服务类。"""

    @staticmethod
    def save_uploads(files: List[Tuple[str, bytes]]) -> List[dict]:
        """保存上传文件到 uploads 目录并创建 pending 状态的数据库记录。

        Args:
            files: [(原始文件名, 文件字节), ...]

        Returns:
            新建的文档记录列表（status=pending，等待后台入库）

        Raises:
            ValidationException: 文件类型不支持、文件为空或超过大小限制
        """
        from ..rag.indexing import SUPPORTED_EXTENSIONS, UPLOAD_DIR, ensure_directories

        # 先整批校验：任一文件不合法即整批拒绝，避免"半成功"状态
        for filename, data in files:
            ext = Path(filename).suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS:
                raise ExceptionFactory.validation(
                    f"不支持的文件类型 {ext or '(无扩展名)'}：{filename}，"
                    f"支持：{', '.join(sorted(SUPPORTED_EXTENSIONS))}"
                )
            if not data:
                raise ExceptionFactory.validation(f"文件为空：{filename}")
            if len(data) > MAX_UPLOAD_SIZE:
                raise ExceptionFactory.validation(f"文件超过 50MB 限制（{len(data) / 1024 / 1024:.1f}MB）：{filename}")

        ensure_directories()
        saved = []
        with DatabaseFactory.session_scope() as session:
            for filename, data in files:
                # 同名文件追加短哈希，避免覆盖已入库的同名文件
                target = UPLOAD_DIR / Path(filename).name
                if target.exists():
                    target = UPLOAD_DIR / f"{target.stem}_{uuid.uuid4().hex[:8]}{target.suffix}"
                target.write_bytes(data)

                doc = Document(
                    file_name=target.name,
                    file_path=str(target),
                    status="pending",
                    file_size=len(data),
                )
                session.add(doc)
                session.flush()
                saved.append(doc.to_dict())

        logger.info(f"接收上传文件 {len(saved)} 个: {[d['file_name'] for d in saved]}")
        return saved

    @staticmethod
    def ingest_documents(document_ids: List[int]) -> None:
        """后台入库任务：逐份解析、清洗、切块、写入向量库，并回写文档状态。

        供 FastAPI BackgroundTasks 调用；单份失败不影响其余文档。
        embedding 模型已在 indexing 模块内缓存，逐份处理不会重复加载权重。
        """
        from ..rag.indexing import ingest_uploaded_files

        for doc_id in document_ids:
            try:
                with DatabaseFactory.session_scope() as session:
                    doc = session.query(Document).filter(Document.id == doc_id).first()
                    if doc is None:
                        continue
                    doc.status = "processing"
                    session.flush()
                    file_path = doc.file_path

                stats = ingest_uploaded_files([Path(file_path)])

                with DatabaseFactory.session_scope() as session:
                    doc = session.query(Document).filter(Document.id == doc_id).first()
                    if doc is not None:
                        doc.status = "completed"
                        doc.chunk_count = stats["document_count"]
                logger.info(f"文档入库完成: id={doc_id}, 切块 {stats['document_count']} 个")
            except Exception as e:
                logger.error(f"文档入库失败: id={doc_id}: {e}")
                with DatabaseFactory.session_scope() as session:
                    doc = session.query(Document).filter(Document.id == doc_id).first()
                    if doc is not None:
                        doc.status = "failed"
                        doc.metadata_json = json.dumps({"error": str(e)}, ensure_ascii=False)

    @staticmethod
    def get_documents(
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[dict]:
        """获取文档列表。

        Args:
            status: 文档状态过滤（pending/processing/completed/failed）
            limit: 返回数量限制
            offset: 偏移量

        Returns:
            文档列表
        """
        try:
            with DatabaseFactory.session_scope() as session:
                query = session.query(Document)

                if status:
                    query = query.filter(Document.status == status)

                documents = query.order_by(Document.created_at.desc()).offset(offset).limit(limit).all()

                return [doc.to_dict() for doc in documents]
        except Exception as e:
            logger.error(f"获取文档列表失败: {e}")
            raise ExceptionFactory.database_error(f"获取文档列表失败: {e}")

    @staticmethod
    def get_document(document_id: int) -> dict:
        """获取文档详情。

        Args:
            document_id: 文档ID

        Returns:
            文档详情
        """
        try:
            with DatabaseFactory.session_scope() as session:
                document = session.query(Document).filter(Document.id == document_id).first()

                if document is None:
                    raise ExceptionFactory.not_found(
                        f"文档不存在: {document_id}",
                        ErrorCode.NOT_FOUND,
                    )

                return document.to_dict()
        except Exception as e:
            if isinstance(e, BaseException):
                raise
            logger.error(f"获取文档详情失败: {e}")
            raise ExceptionFactory.database_error(f"获取文档详情失败: {e}")

    @staticmethod
    def delete_document(document_id: int) -> bool:
        """删除文档。

        Args:
            document_id: 文档ID

        Returns:
            是否成功
        """
        try:
            with DatabaseFactory.session_scope() as session:
                document = session.query(Document).filter(Document.id == document_id).first()

                if document is None:
                    raise ExceptionFactory.not_found(
                        f"文档不存在: {document_id}",
                        ErrorCode.NOT_FOUND,
                    )

                # 删除文件
                file_path = Path(document.file_path)
                if file_path.exists():
                    file_path.unlink()
                    logger.info(f"删除文件: {file_path}")

                # 删除数据库记录
                session.delete(document)
                session.flush()

                logger.info(f"删除文档: {document_id}")
                return True
        except Exception as e:
            if isinstance(e, BaseException):
                raise
            logger.error(f"删除文档失败: {e}")
            raise ExceptionFactory.database_error(f"删除文档失败: {e}")

    @staticmethod
    def get_statistics() -> dict:
        """获取知识库统计。

        Returns:
            统计数据
        """
        try:
            with DatabaseFactory.session_scope() as session:
                from sqlalchemy import func

                # 总文档数
                total_count = session.query(func.count(Document.id)).scalar()

                # 各状态文档数
                status_counts = {}
                for status in ["pending", "processing", "completed", "failed"]:
                    count = session.query(func.count(Document.id)).filter(Document.status == status).scalar()
                    status_counts[status] = count

                # 总切块数
                total_chunks = session.query(func.sum(Document.chunk_count)).scalar() or 0

                # 总文件大小
                total_size = session.query(func.sum(Document.file_size)).scalar() or 0

                return {
                    "total_documents": total_count,
                    "status_counts": status_counts,
                    "total_chunks": total_chunks,
                    "total_size_bytes": total_size,
                    "total_size_mb": round(total_size / (1024 * 1024), 2) if total_size else 0,
                }
        except Exception as e:
            logger.error(f"获取知识库统计失败: {e}")
            raise ExceptionFactory.database_error(f"获取知识库统计失败: {e}")
