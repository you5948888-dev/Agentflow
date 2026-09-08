"""知识库文档模型。"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text

from ..core.database import Base
from ..utils.helpers import utc_now
from .base import fmt_datetime, parse_json


class Document(Base):
    """知识库中的一份文档及其入库状态。"""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=True)
    content = Column(Text, nullable=True)
    status = Column(String(20), default="pending")  # pending/processing/completed/failed
    chunk_count = Column(Integer, default=0)
    file_size = Column(Integer, default=0)
    metadata_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now)

    def to_dict(self) -> dict:
        """序列化为字典。"""
        data = {
            "id": self.id,
            "file_name": self.file_name,
            "file_path": self.file_path,
            "status": self.status,
            "chunk_count": self.chunk_count,
            "file_size": self.file_size,
            "content": self.content,
            "message": self.status_message(self.status),
            "created_at": fmt_datetime(self.created_at),
            "updated_at": fmt_datetime(self.updated_at),
        }
        metadata = parse_json(self.metadata_json)
        if metadata:
            data["metadata"] = metadata
        return data

    @staticmethod
    def status_message(status: str) -> str:
        """状态的中文说明。"""
        return {
            "pending": "等待处理",
            "processing": "处理中",
            "completed": "已完成",
            "failed": "失败",
        }.get(status, status)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Document {self.id} - {self.file_name}>"
