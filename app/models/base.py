"""模型公共抽象与工具。

提供：
- get_mixin: 常用字段基类，避免重复定义 created_at / is_active 等
- parse_json: 解析 metadata_json 的通用工具
"""

from datetime import datetime
from typing import Any, Optional

from ..core.database import Base  # noqa: F401  (供各模型复用同一声明式基类)


def parse_json(raw: Optional[str]) -> dict:
    """解析 JSON 字符串，失败时返回空字典。"""
    if not raw:
        return {}
    import json

    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def fmt_datetime(value: Any) -> Optional[str]:
    """将 datetime 序列化为 ISO 字符串，空值返回 None。"""
    if value is None:
        return None
    return value.isoformat()
