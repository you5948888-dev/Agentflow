"""多模态处理模块。

提供多模态内容处理：
- 图片处理（OCR 文字提取、内容分析，走 OpenAI 兼容视觉接口）
- 表格处理
- 多模态融合

视觉能力依赖 `VISION_URL` / `VISION_KEY` / `VISION_MODEL` 环境变量
（见 `app.core.provider_settings.vision_settings`），未配置时抛出可操作错误。
"""

import base64
import json
import re
from abc import ABC, abstractmethod
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx

from ..core import BaseException, ErrorCode, ExceptionFactory, get_logger
from ..core.provider_settings import vision_settings

logger = get_logger(__name__)


class ModalityType(str, Enum):
    """模态类型枚举。"""

    TEXT = "text"
    IMAGE = "image"
    TABLE = "table"
    AUDIO = "audio"
    VIDEO = "video"


class BaseModalityProcessor(ABC):
    """模态处理器基类。"""

    def __init__(self, modality_type: ModalityType):
        """初始化处理器。

        Args:
            modality_type: 模态类型
        """
        self.modality_type = modality_type
        self.logger = get_logger(f"modality.{modality_type.value}")

    @abstractmethod
    def process(self, content: Any) -> Dict[str, Any]:
        """处理内容。

        Args:
            content: 输入内容

        Returns:
            处理结果
        """
        pass

    @abstractmethod
    def extract_text(self, content: Any) -> str:
        """提取文本。

        Args:
            content: 输入内容

        Returns:
            提取的文本
        """
        pass


class ImageProcessor(BaseModalityProcessor):
    """图片处理器（OCR 与内容分析均调用视觉大模型完成）。"""

    # 常见图片后缀 → MIME，未知名义上按 jpeg 处理（视觉接口对 data URL 的 MIME 不敏感）
    _MIME_MAP = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
    }

    def __init__(self):
        """初始化图片处理器。"""
        super().__init__(ModalityType.IMAGE)

    @classmethod
    def _load_image(cls, content: Any) -> Tuple[bytes, str]:
        """把路径或字节统一成 (图片字节, MIME)。

        入口数据：图片路径 str 或原始字节；出口：可编码进 data URL 的字节与 MIME。
        """
        if isinstance(content, (str, Path)):
            path = Path(content)
            if not path.exists():
                raise ExceptionFactory.not_found(f"图片文件不存在: {content}")
            return path.read_bytes(), cls._MIME_MAP.get(path.suffix.lower(), "image/jpeg")
        if isinstance(content, bytes):
            return content, "image/jpeg"
        raise ExceptionFactory.validation("不支持的图片输入，仅接受文件路径或字节数据")

    def _ask_vision_model(self, content: Any, prompt: str) -> str:
        """调用 OpenAI 兼容视觉接口并返回文本回答。

        数据流：图片 → base64 data URL → chat/completions（多模态 content 数组）→ 文本。
        关键参数：temperature 压低保证 OCR/描述稳定；未配置 VISION_KEY 时给出可操作错误。
        """
        settings = vision_settings()
        if not settings["available"]:
            raise ExceptionFactory.validation(
                "视觉模型未配置：请在 .env 中设置 VISION_URL / VISION_KEY / VISION_MODEL，"
                "或当前提供商的 {PREFIX}_MULTIMODAL_URL / {PREFIX}_MULTIMODAL_KEY / {PREFIX}_MULTIMODAL_MODEL"
            )

        image_bytes, mime = self._load_image(content)
        image_b64 = base64.b64encode(image_bytes).decode("ascii")

        try:
            resp = httpx.post(
                f"{settings['base']}/v1/chat/completions",
                json={
                    "model": settings["model"],
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{image_b64}"}},
                                {"type": "text", "text": prompt},
                            ],
                        }
                    ],
                    "temperature": 0.1,
                    "max_tokens": 2048,
                    "stream": False,
                },
                headers={"Authorization": f"Bearer {settings['key']}"},
                timeout=60.0,
            )
        except httpx.HTTPError as e:
            raise ExceptionFactory.llm_error(f"视觉接口请求失败: {e}")

        if resp.status_code != 200:
            raise ExceptionFactory.llm_error(f"视觉接口返回 {resp.status_code}: {resp.text[:200]}")

        try:
            return resp.json()["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError, TypeError) as e:
            raise ExceptionFactory.llm_error(f"视觉接口响应结构异常: {e}")

    def process(self, content: Any) -> Dict[str, Any]:
        """处理图片。

        Args:
            content: 图片路径或字节数据

        Returns:
            处理结果
        """
        try:
            if isinstance(content, str):
                # 文件路径
                path = Path(content)
                if not path.exists():
                    raise ExceptionFactory.not_found(f"图片文件不存在: {content}")

                return {
                    "type": "image",
                    "path": str(path),
                    "size": path.stat().st_size,
                    "format": path.suffix.lower(),
                }
            elif isinstance(content, bytes):
                # 字节数据
                return {
                    "type": "image",
                    "size": len(content),
                    "format": "unknown",
                }
            else:
                raise ExceptionFactory.validation("不支持的图片格式")
        except Exception as e:
            if isinstance(e, BaseException):
                raise
            self.logger.error(f"图片处理失败: {e}")
            raise ExceptionFactory.wrap_exception(e)

    def extract_text(self, content: Any) -> str:
        """从图片提取文本（视觉大模型 OCR）。

        Args:
            content: 图片路径或字节数据

        Returns:
            图片中的全部文字（无文字时返回空字符串）
        """
        text = self._ask_vision_model(
            content,
            "请提取图片中的全部文字，按原有阅读顺序输出。"
            "只输出文字本身，不要添加任何解释、说明或格式标记；图中没有文字时输出空。",
        )
        return text

    def analyze_image(self, content: Any) -> Dict[str, Any]:
        """分析图片内容：整体描述 + 主要对象 + 图中文字。

        视觉模型按 JSON 约定输出，解析失败时降级为纯文本描述，保证结构可用。
        """
        raw = self._ask_vision_model(
            content,
            "请分析这张图片，严格按以下 JSON 格式输出（不要输出其他任何内容）：\n"
            '{"description": "一段对图片内容的中文描述", "objects": ["图中主要对象1", "对象2"], '
            '"text": "图中出现的文字，没有则为空字符串"}',
        )

        # 模型可能输出 ```json 代码块包裹的 JSON，先剥壳再解析
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE).strip()
        try:
            parsed = json.loads(cleaned)
            return {
                "description": str(parsed.get("description", "")),
                "objects": [str(o) for o in parsed.get("objects", [])],
                "text": str(parsed.get("text", "")),
            }
        except (json.JSONDecodeError, AttributeError, TypeError):
            self.logger.warning("视觉模型未按 JSON 返回，降级为纯文本描述")
            return {"description": raw, "objects": [], "text": ""}


class TableProcessor(BaseModalityProcessor):
    """表格处理器。"""

    def __init__(self):
        """初始化表格处理器。"""
        super().__init__(ModalityType.TABLE)

    def process(self, content: Any) -> Dict[str, Any]:
        """处理表格。

        Args:
            content: 表格数据（DataFrame、列表、字典等）

        Returns:
            处理结果
        """
        try:
            import pandas as pd

            if isinstance(content, pd.DataFrame):
                df = content
            elif isinstance(content, list):
                df = pd.DataFrame(content)
            elif isinstance(content, dict):
                df = pd.DataFrame(content)
            else:
                raise ExceptionFactory.validation("不支持的表格格式")

            return {
                "type": "table",
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": df.columns.tolist(),
                "sample": df.head(5).to_dict(orient="records"),
            }
        except ImportError:
            raise ExceptionFactory.validation("请安装 pandas")
        except Exception as e:
            if isinstance(e, BaseException):
                raise
            self.logger.error(f"表格处理失败: {e}")
            raise ExceptionFactory.wrap_exception(e)

    def extract_text(self, content: Any) -> str:
        """从表格提取文本。

        Args:
            content: 表格数据

        Returns:
            提取的文本
        """
        try:
            import pandas as pd

            if isinstance(content, pd.DataFrame):
                df = content
            elif isinstance(content, (list, dict)):
                df = pd.DataFrame(content)
            else:
                return ""

            # 转换为Markdown表格
            return df.to_markdown(index=False)
        except Exception as e:
            self.logger.error(f"表格文本提取失败: {e}")
            return ""

    def analyze_table(self, content: Any) -> Dict[str, Any]:
        """分析表格结构。

        Args:
            content: 表格数据

        Returns:
            分析结果
        """
        try:
            import pandas as pd

            if isinstance(content, pd.DataFrame):
                df = content
            elif isinstance(content, (list, dict)):
                df = pd.DataFrame(content)
            else:
                return {}

            return {
                "rows": len(df),
                "columns": len(df.columns),
                "column_types": df.dtypes.astype(str).to_dict(),
                "missing_values": df.isnull().sum().to_dict(),
                "summary": df.describe().to_dict() if len(df) > 0 else {},
            }
        except Exception as e:
            self.logger.error(f"表格分析失败: {e}")
            return {}


class ModalityFactory:
    """模态工厂。

    使用示例：
        # 获取图片处理器
        processor = ModalityFactory.get_processor(ModalityType.IMAGE)

        # 处理内容
        result = processor.process("path/to/image.png")
    """

    _processors: Dict[ModalityType, BaseModalityProcessor] = {}

    @classmethod
    def get_processor(cls, modality_type: ModalityType) -> BaseModalityProcessor:
        """获取处理器。

        Args:
            modality_type: 模态类型

        Returns:
            处理器实例
        """
        if modality_type not in cls._processors:
            cls._processors[modality_type] = cls._create_processor(modality_type)
        return cls._processors[modality_type]

    @classmethod
    def _create_processor(cls, modality_type: ModalityType) -> BaseModalityProcessor:
        """创建处理器。

        Args:
            modality_type: 模态类型

        Returns:
            处理器实例
        """
        if modality_type == ModalityType.IMAGE:
            return ImageProcessor()
        elif modality_type == ModalityType.TABLE:
            return TableProcessor()
        else:
            raise ExceptionFactory.validation(f"不支持的模态类型: {modality_type}")


# 便捷函数
def process_image(content: Any) -> Dict[str, Any]:
    """处理图片。"""
    processor = ModalityFactory.get_processor(ModalityType.IMAGE)
    return processor.process(content)


def process_table(content: Any) -> Dict[str, Any]:
    """处理表格。"""
    processor = ModalityFactory.get_processor(ModalityType.TABLE)
    return processor.process(content)
