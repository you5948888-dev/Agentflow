"""配置管理与验证模块测试。"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import ConfigFactory, get_config, get_config_section
from app.core.validator import ConfigValidator, ValidationResult


class TestConfigFactory:
    def test_singleton(self):
        assert ConfigFactory() is ConfigFactory()

    def test_get_nested_key(self):
        ConfigFactory().set("llm.model", "qwen")
        assert ConfigFactory().get("llm.model") == "qwen"

    def test_get_missing_key_returns_default(self):
        assert ConfigFactory().get("nonexistent.key", "fallback") == "fallback"
        assert ConfigFactory().get("nonexistent.key") is None

    def test_set_creates_nested_structure(self):
        ConfigFactory().set("a.b.c", 1)
        assert ConfigFactory().get("a.b.c") == 1

    def test_get_section(self):
        ConfigFactory().set("db.host", "localhost")
        ConfigFactory().set("db.port", 5432)
        section = ConfigFactory().get_section("db")
        assert section == {"host": "localhost", "port": 5432}

    def test_to_dict_is_copy(self):
        ConfigFactory().set("k", "v")
        d = ConfigFactory().to_dict()
        d["k"] = "changed"
        assert ConfigFactory().get("k") == "v"

    def test_convenience_functions(self):
        ConfigFactory().set("foo.bar", "baz")
        assert get_config("foo.bar") == "baz"
        assert get_config_section("foo") == {"bar": "baz"}


class TestValidationResult:
    def test_to_dict(self):
        result = ValidationResult(valid=True, errors=[], warnings=["w1"])
        assert result.to_dict() == {"valid": True, "errors": [], "warnings": ["w1"]}

    def test_invalid_result(self):
        result = ValidationResult(valid=False, errors=["e1"], warnings=[])
        assert result.to_dict()["valid"] is False
        assert result.to_dict()["errors"] == ["e1"]


class TestConfigValidator:
    def test_check_python_version_current(self):
        validator = ConfigValidator()
        result = validator._check_python_version()
        # 当前环境为 3.10+，应通过
        assert result.valid

    def test_validate_all_returns_validation_result(self):
        validator = ConfigValidator()
        result = validator.validate_all()
        assert hasattr(result, "valid")
        assert hasattr(result, "errors")
        assert hasattr(result, "warnings")
        assert isinstance(result.to_dict(), dict)

    def test_check_config_dir(self):
        validator = ConfigValidator()
        result = validator._check_config()
        # 应提示 config/config.yaml（存在与否都会给出 warning 或通过）
        assert isinstance(result.valid, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
