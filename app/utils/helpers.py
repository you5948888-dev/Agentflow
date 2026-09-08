"""工具函数库。

提供常用工具函数：
- 字符串处理
- 数据验证
- 格式化
- 加密
"""

import hashlib
import json
import re
import uuid
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional, Union


def utc_now() -> datetime:
    """返回当前 UTC 时间（naive，与既有 SQLite DateTime 存储兼容）。

    `datetime.utcnow()` 已在 Python 3.12 弃用；统一使用该函数替代，
    避免 aware/naive 混用导致的比较异常。
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


def generate_id(prefix: str = "") -> str:
    """生成唯一ID。

    Args:
        prefix: ID前缀

    Returns:
        唯一ID
    """
    uid = uuid.uuid4().hex[:8]
    return f"{prefix}{uid}" if prefix else uid


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """截断文本。

    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀

    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def extract_keywords(text: str, min_length: int = 2, max_length: int = 4) -> List[str]:
    """提取关键词。

    Args:
        text: 文本
        min_length: 最小词长
        max_length: 最大词长

    Returns:
        关键词列表
    """
    pattern = f"[\u4e00-\u9fff]{{{min_length},{max_length}}}"
    return re.findall(pattern, text)


_CJK_RE = re.compile(r"[\u4e00-\u9fff]+")


def chinese_ngrams(text: str, n: int = 2) -> List[str]:
    """提取中文 n-gram 词项。

    中文没有天然的空格分词，检索/关键词匹配采用 n-gram 切分。
    仅对每段「连续汉字」做 n-gram，跨边界（数字、英文、标点）不切分，
    因此「最低160学分」会得到「最低」「学分」两段各自的 n-gram。

    与 extract_keywords 的区别：extract_keywords 用贪婪区间匹配整段汉字，
    会把「人工智能专业」整体当作一个关键词，无法用于关键词覆盖率计算；
    本函数返回真正的逐字滑动 n-gram。

    Args:
        text: 输入文本
        n: n-gram 长度，默认 2（二元语法）

    Returns:
        n-gram 词项列表，例如 chinese_ngrams("人工智能专业") -> ["人工","工智","智能","能专","专业"]
    """
    grams: List[str] = []
    for run in _CJK_RE.findall(text):
        for i in range(len(run) - n + 1):
            grams.append(run[i : i + n])
    return grams


def extract_numbers(text: str) -> List[float]:
    """提取数字。

    Args:
        text: 文本

    Returns:
        数字列表
    """
    return [float(n) for n in re.findall(r"\d+\.?\d*", text)]


def clean_text(text: str) -> str:
    """清理文本。

    Args:
        text: 原始文本

    Returns:
        清理后的文本
    """
    # 去除多余空白
    text = re.sub(r"\s+", " ", text)
    # 去除首尾空白
    text = text.strip()
    return text


def normalize_query(query: str) -> str:
    """规范化查询。

    Args:
        query: 原始查询

    Returns:
        规范化后的查询
    """
    # 去除多余空白
    query = re.sub(r"\s+", " ", query)
    # 去除首尾空白
    query = query.strip()
    # 统一标点符号
    query = query.replace("？", "?").replace("，", ",").replace("。", ".")
    return query


def hash_text(text: str) -> str:
    """计算文本哈希。

    Args:
        text: 文本

    Returns:
        MD5哈希值
    """
    return hashlib.md5(text.encode()).hexdigest()


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """安全JSON解析。

    Args:
        json_str: JSON字符串
        default: 默认值

    Returns:
        解析结果
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default


def format_datetime(dt: datetime, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """格式化日期时间。

    Args:
        dt: 日期时间
        fmt: 格式

    Returns:
        格式化后的字符串
    """
    return dt.strftime(fmt)


def parse_datetime(dt_str: str, fmt: str = "%Y-%m-%d %H:%M:%S") -> Optional[datetime]:
    """解析日期时间。

    Args:
        dt_str: 日期时间字符串
        fmt: 格式

    Returns:
        日期时间对象
    """
    try:
        return datetime.strptime(dt_str, fmt)
    except ValueError:
        return None


def flatten_dict(d: Dict[str, Any], parent_key: str = "", sep: str = ".") -> Dict[str, Any]:
    """扁平化字典。

    Args:
        d: 原始字典
        parent_key: 父键
        sep: 分隔符

    Returns:
        扁平化后的字典
    """
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep).items())
        else:
            items.append((new_key, v))
    return dict(items)


def merge_dicts(*dicts: Dict[str, Any]) -> Dict[str, Any]:
    """合并字典。

    Args:
        *dicts: 多个字典

    Returns:
        合并后的字典
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def is_valid_email(email: str) -> bool:
    """验证邮箱格式。

    Args:
        email: 邮箱地址

    Returns:
        是否有效
    """
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def is_valid_phone(phone: str) -> bool:
    """验证手机号格式。

    Args:
        phone: 手机号

    Returns:
        是否有效
    """
    pattern = r"^1[3-9]\d{9}$"
    return bool(re.match(pattern, phone))


def calculate_similarity(text1: str, text2: str) -> float:
    """计算文本相似度（简单版）。

    Args:
        text1: 文本1
        text2: 文本2

    Returns:
        相似度（0-1）
    """
    set1 = set(extract_keywords(text1))
    set2 = set(extract_keywords(text2))

    if not set1 or not set2:
        return 0.0

    intersection = len(set1 & set2)
    union = len(set1 | set2)

    return intersection / union if union > 0 else 0.0


def batch_process(items: List[Any], batch_size: int = 10) -> List[List[Any]]:
    """批量处理。

    Args:
        items: 项目列表
        batch_size: 批次大小

    Returns:
        批次列表
    """
    return [items[i : i + batch_size] for i in range(0, len(items), batch_size)]
