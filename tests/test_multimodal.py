"""多模态图片处理测试。

视觉大模型 HTTP 调用全部以桩替代，不发起真实请求；
覆盖：OCR、图像分析（JSON 解析与降级）、输入归一化、未配置报错、工厂缓存。
"""

import base64
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.exceptions import BaseException
from app.multimodal import ImageProcessor, ModalityFactory, ModalityType

# 1x1 红色 PNG，足够触发真实字节流，又不依赖外部图片资源
PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)


@pytest.fixture()
def vision_env(monkeypatch):
    """配置好视觉模型环境变量。"""
    monkeypatch.setenv("VISION_URL", "https://vision.example.com")
    monkeypatch.setenv("VISION_KEY", "sk-test")
    monkeypatch.setenv("VISION_MODEL", "vl-test")
    return monkeypatch


def _fake_response(text: str):
    class _Resp:
        status_code = 200
        text = ""

        def json(self):
            return {"choices": [{"message": {"content": text}}]}

    return _Resp()


class TestImageOCR:
    def test_requires_vision_config(self, monkeypatch):
        # 清掉所有可能让视觉配置意外可用的环境变量（含真实 .env 注入的内网地址）
        for k in (
            "VISION_URL",
            "VISION_KEY",
            "COMPANY_MULTIMODAL_URL",
            "COMPANY_MULTIMODAL_KEY",
            "AI_PROVIDER",
        ):
            monkeypatch.delenv(k, raising=False)
        with pytest.raises(BaseException, match="视觉模型未配置"):
            ImageProcessor().extract_text(PNG_BYTES)

    def test_ocr_returns_text_and_payload_shape(self, vision_env, monkeypatch):
        captured = {}

        def fake_post(url, json=None, headers=None, timeout=None):
            captured["url"] = url
            captured["json"] = json
            captured["headers"] = headers
            return _fake_response("图中文字ABC")

        monkeypatch.setattr("app.multimodal.httpx.post", fake_post)

        assert ImageProcessor().extract_text(PNG_BYTES) == "图中文字ABC"
        assert captured["url"] == "https://vision.example.com/v1/chat/completions"
        assert captured["json"]["model"] == "vl-test"
        assert captured["headers"]["Authorization"] == "Bearer sk-test"
        content = captured["json"]["messages"][0]["content"]
        assert content[0]["type"] == "image_url"
        assert content[0]["image_url"]["url"].startswith("data:image/jpeg;base64,")
        assert content[1]["type"] == "text"

    def test_ocr_from_path_uses_suffix_mime(self, vision_env, monkeypatch, tmp_path):
        img = tmp_path / "a.png"
        img.write_bytes(PNG_BYTES)
        captured = {}

        def fake_post(url, json=None, headers=None, timeout=None):
            captured["json"] = json
            return _fake_response("x")

        monkeypatch.setattr("app.multimodal.httpx.post", fake_post)
        ImageProcessor().extract_text(str(img))
        data_url = captured["json"]["messages"][0]["content"][0]["image_url"]["url"]
        assert data_url.startswith("data:image/png;base64,")

    def test_http_error_raises_llm_error(self, vision_env, monkeypatch):
        class _Err:
            status_code = 500
            text = "boom"

        monkeypatch.setattr("app.multimodal.httpx.post", lambda *a, **k: _Err())
        with pytest.raises(BaseException, match="500"):
            ImageProcessor().extract_text(PNG_BYTES)


class TestImageAnalyze:
    def test_parses_json_with_code_fence(self, vision_env, monkeypatch):
        payload = json.dumps({"description": "一只猫", "objects": ["猫"], "text": ""}, ensure_ascii=False)
        monkeypatch.setattr(
            "app.multimodal.httpx.post",
            lambda *a, **k: _fake_response(f"```json\n{payload}\n```"),
        )
        result = ImageProcessor().analyze_image(PNG_BYTES)
        assert result == {"description": "一只猫", "objects": ["猫"], "text": ""}

    def test_fallback_on_non_json(self, vision_env, monkeypatch):
        monkeypatch.setattr(
            "app.multimodal.httpx.post",
            lambda *a, **k: _fake_response("这是一段纯文本描述"),
        )
        result = ImageProcessor().analyze_image(PNG_BYTES)
        assert result["description"] == "这是一段纯文本描述"
        assert result["objects"] == []
        assert result["text"] == ""


class TestImageProcessAndFactory:
    def test_process_bytes(self):
        result = ImageProcessor().process(PNG_BYTES)
        assert result["type"] == "image"
        assert result["size"] == len(PNG_BYTES)

    def test_process_path(self, tmp_path):
        img = tmp_path / "b.png"
        img.write_bytes(PNG_BYTES)
        result = ImageProcessor().process(str(img))
        assert result["format"] == ".png"
        assert result["size"] == len(PNG_BYTES)

    def test_process_missing_file_raises(self):
        with pytest.raises(BaseException):
            ImageProcessor().process("no_such_file_xyz.png")

    def test_load_image_rejects_bad_input(self):
        with pytest.raises(BaseException):
            ImageProcessor()._load_image(12345)

    def test_factory_caches_processors(self):
        a = ModalityFactory.get_processor(ModalityType.IMAGE)
        b = ModalityFactory.get_processor(ModalityType.IMAGE)
        assert a is b


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
