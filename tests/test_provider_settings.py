"""提供商解析与模型切换链路测试。

覆盖：
- text_settings 的环境变量解析与默认值回退；
- current_provider 的非法值兜底；
- /api/models/switch 切换后 chat 路径解析跟随生效（统一来源）。
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.provider_settings import current_provider, text_settings, vision_settings


@pytest.fixture()
def clean_env(monkeypatch):
    """清除所有提供商相关环境变量，保证用例间隔离。"""
    keys = [
        "AI_PROVIDER",
        "COMPANY_TEXT_URL",
        "COMPANY_TEXT_KEY",
        "COMPANY_TEXT_MODEL",
        "PUBLIC_TEXT_URL",
        "PUBLIC_TEXT_KEY",
        "PUBLIC_TEXT_MODEL",
        "DEEPSEEK_URL",
        "DEEPSEEK_KEY",
        "DEEPSEEK_MODEL",
        "MIMO_URL",
        "MIMO_KEY",
        "MIMO_MODEL",
        "OPENAI_URL",
        "OPENAI_KEY",
        "OPENAI_MODEL",
        "VISION_URL",
        "VISION_KEY",
        "VISION_MODEL",
        "COMPANY_MULTIMODAL_URL",
        "COMPANY_MULTIMODAL_KEY",
        "COMPANY_MULTIMODAL_MODEL",
        "PUBLIC_MULTIMODAL_URL",
        "PUBLIC_MULTIMODAL_KEY",
        "PUBLIC_MULTIMODAL_MODEL",
    ]
    for k in keys:
        monkeypatch.delenv(k, raising=False)
    return monkeypatch


class TestTextSettings:
    def test_default_provider_is_company(self, clean_env):
        assert current_provider() == "company_internal"
        s = text_settings()
        assert s["provider"] == "company_internal"
        assert s["base"] == "http://1.194.201.134:50178"
        assert s["model"] == "Qwen3-32B-FP8"
        assert s["available"] is True

    def test_invalid_provider_falls_back(self, clean_env):
        clean_env.setenv("AI_PROVIDER", "nonexistent")
        assert current_provider() == "company_internal"

    def test_public_defaults_and_key_requirement(self, clean_env):
        s = text_settings("public")
        assert s["base"] == "https://dashscope.aliyuncs.com/compatible-mode"
        assert s["model"] == "qwen-turbo"
        assert s["available"] is False  # 公网必须有 Key

        clean_env.setenv("PUBLIC_TEXT_KEY", "sk-test")
        s = text_settings("public")
        assert s["available"] is True

    def test_deepseek_default_url(self, clean_env):
        clean_env.setenv("DEEPSEEK_KEY", "sk-x")
        s = text_settings("deepseek")
        assert s["base"] == "https://api.deepseek.com"
        assert s["available"] is True

    def test_env_override_url(self, clean_env):
        clean_env.setenv("OPENAI_KEY", "sk-x")
        clean_env.setenv("OPENAI_URL", "https://my-gateway.example.com/")
        s = text_settings("openai")
        assert s["base"] == "https://my-gateway.example.com"  # 末尾斜杠被剥掉

    def test_mimo_unavailable_without_url(self, clean_env):
        clean_env.setenv("MIMO_KEY", "sk-x")
        s = text_settings("mimo")
        assert s["available"] is False

    def test_unknown_provider(self, clean_env):
        s = text_settings("ghost")
        assert s["available"] is False
        assert s["base"] == ""


class TestSwitchPropagation:
    """切换 AI_PROVIDER 后，调用路径读取的配置应跟随变化。"""

    def test_switch_propagates_to_text_settings(self, clean_env):
        from app.core.provider_settings import current_provider as cp
        from app.core.provider_settings import text_settings as ts

        clean_env.setenv("PUBLIC_TEXT_KEY", "sk-public")

        assert cp() == "company_internal"
        clean_env.setenv("AI_PROVIDER", "public")
        assert cp() == "public"
        assert ts()["base"] == "https://dashscope.aliyuncs.com/compatible-mode"
        assert ts()["available"] is True


class TestModelAPI:
    """模型管理接口（需应用 lifespan 初始化数据库）。"""

    @pytest.fixture(scope="class")
    def client(self, tmp_path_factory):
        import os

        db_path = tmp_path_factory.mktemp("model_api_db") / "t.db"
        old = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = f"sqlite:///{db_path.as_posix()}"

        from fastapi.testclient import TestClient

        from app.main import app

        with TestClient(app) as c:
            yield c

        if old is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = old

    def test_current(self, client):
        resp = client.get("/api/models/current")
        assert resp.status_code == 200
        body = resp.json()
        assert body["current_provider"] in {p["id"] for p in body["providers"]}

    def test_switch_unknown_provider_rejected(self, client):
        resp = client.post("/api/models/switch", json={"provider": "ghost"})
        assert resp.status_code == 400

    def test_switch_unconfigured_provider_rejected(self, client, monkeypatch):
        # mimo 无默认 URL 且未配置 Key，切换应被拒绝
        for k in ("MIMO_URL", "MIMO_KEY", "MIMO_MODEL"):
            monkeypatch.delenv(k, raising=False)
        resp = client.post("/api/models/switch", json={"provider": "mimo"})
        assert resp.status_code == 400


class TestVisionSettings:
    """视觉模型配置解析：VISION_* 优先，回落 {PREFIX}_MULTIMODAL_*，最后公网缺省。"""

    def test_defaults_and_key_requirement(self, clean_env):
        s = vision_settings()
        assert s["base"] == "https://dashscope.aliyuncs.com/compatible-mode"
        assert s["model"] == "qwen-vl-max"
        assert s["available"] is False  # 公网缺省端点无 Key 不可用

        clean_env.setenv("VISION_KEY", "sk-v")
        s = vision_settings()
        assert s["available"] is True

    def test_env_override(self, clean_env):
        clean_env.setenv("VISION_URL", "http://10.0.0.1:9000/")
        clean_env.setenv("VISION_KEY", "k")
        clean_env.setenv("VISION_MODEL", "Qwen2-VL-7B")
        s = vision_settings()
        assert s["base"] == "http://10.0.0.1:9000"  # 尾部斜杠被裁掉
        assert s["model"] == "Qwen2-VL-7B"

    def test_company_multimodal_fallback(self, clean_env):
        """company_internal 下 COMPANY_MULTIMODAL_* 生效且内网地址免 Key。"""
        clean_env.setenv("COMPANY_MULTIMODAL_URL", "http://10.0.0.2:8000")
        clean_env.setenv("COMPANY_MULTIMODAL_MODEL", "qwen2.5-vl-32b-Instruct")
        s = vision_settings()
        assert s["provider"] == "company_internal"
        assert s["base"] == "http://10.0.0.2:8000"
        assert s["model"] == "qwen2.5-vl-32b-Instruct"
        assert s["available"] is True  # 显式内网地址免 Key

    def test_vision_env_takes_priority_over_provider_vars(self, clean_env):
        clean_env.setenv("COMPANY_MULTIMODAL_URL", "http://10.0.0.2:8000")
        clean_env.setenv("VISION_URL", "http://10.0.0.3:9000")
        clean_env.setenv("VISION_KEY", "k")
        s = vision_settings()
        assert s["base"] == "http://10.0.0.3:9000"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
