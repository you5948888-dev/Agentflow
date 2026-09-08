"""工具函数库测试。"""

import sys
from datetime import datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.helpers import (
    batch_process,
    calculate_similarity,
    chinese_ngrams,
    clean_text,
    extract_keywords,
    extract_numbers,
    flatten_dict,
    format_datetime,
    generate_id,
    hash_text,
    is_valid_email,
    is_valid_phone,
    merge_dicts,
    normalize_query,
    parse_datetime,
    safe_json_loads,
    truncate_text,
)


class TestGenerateId:
    def test_generate_id_no_prefix(self):
        uid = generate_id()
        assert isinstance(uid, str)
        assert len(uid) == 8
        assert generate_id() != generate_id()

    def test_generate_id_with_prefix(self):
        uid = generate_id(prefix="req-")
        assert uid.startswith("req-")
        assert len(uid) == 12


class TestTruncateText:
    def test_short_text_unchanged(self):
        assert truncate_text("短文本", max_length=10) == "短文本"

    def test_long_text_truncated(self):
        result = truncate_text("这是一个很长的文本内容", max_length=10)
        assert len(result) <= 10
        assert result.endswith("...")

    def test_custom_suffix(self):
        result = truncate_text("长文本内容测试", max_length=6, suffix="..")
        assert result.endswith("..")


class TestExtractKeywords:
    def test_basic(self):
        words = extract_keywords("人工智能专业")
        assert len(words) >= 1

    def test_mixed_text(self):
        words = extract_keywords("深度学习是机器学习的一部分")
        assert "深度学习" in words

    def test_no_chinese(self):
        assert extract_keywords("abc 123") == []


class TestChineseNgrams:
    def test_bigram(self):
        assert chinese_ngrams("人工智能") == ["人工", "工智", "智能"]

    def test_trigram(self):
        assert chinese_ngrams("人工智能专业", n=3) == ["人工智", "工智能", "智能专", "能专业"]

    def test_run_boundaries(self):
        # 跨数字/标点不切分，仅对连续汉字段做 n-gram
        result = chinese_ngrams("最低160学分")
        assert "最低" in result
        assert "学分" in result

    def test_empty(self):
        assert chinese_ngrams("") == []
        assert chinese_ngrams("123") == []


class TestExtractNumbers:
    def test_integers_and_floats(self):
        assert extract_numbers("得分 3.5 和 10 分") == [3.5, 10.0]

    def test_no_numbers(self):
        assert extract_numbers("没有数字") == []


class TestCleanText:
    def test_strip_whitespace(self):
        assert clean_text("  多余  空白  ") == "多余 空白"


class TestNormalizeQuery:
    def test_punctuation(self):
        assert normalize_query("什么是？") == "什么是?"

    def test_whitespace(self):
        assert normalize_query("  hello   world  ") == "hello world"


class TestHashText:
    def test_md5(self):
        assert hash_text("hello") == "5d41402abc4b2a76b9719d911017c592"
        assert hash_text("hello") == hash_text("hello")
        assert hash_text("hello") != hash_text("world")


class TestSafeJsonLoads:
    def test_valid_json(self):
        assert safe_json_loads('{"a": 1}') == {"a": 1}

    def test_invalid_json_returns_default(self):
        assert safe_json_loads("{invalid", default={}) == {}

    def test_none_input(self):
        assert safe_json_loads(None, default=[]) == []


class TestDatetime:
    def test_format(self):
        dt = datetime(2026, 9, 8, 12, 30, 0)
        assert format_datetime(dt) == "2026-09-08 12:30:00"

    def test_parse_valid(self):
        dt = parse_datetime("2026-09-08 12:30:00")
        assert dt == datetime(2026, 9, 8, 12, 30, 0)

    def test_parse_invalid(self):
        assert parse_datetime("not-a-date") is None


class TestFlattenDict:
    def test_nested(self):
        d = {"a": {"b": 1, "c": {"d": 2}}, "e": 3}
        flat = flatten_dict(d)
        assert flat == {"a.b": 1, "a.c.d": 2, "e": 3}

    def test_custom_sep(self):
        d = {"a": {"b": 1}}
        assert flatten_dict(d, sep="/") == {"a/b": 1}


class TestMergeDicts:
    def test_merge(self):
        assert merge_dicts({"a": 1}, {"b": 2}, {"a": 3}) == {"a": 3, "b": 2}

    def test_empty(self):
        assert merge_dicts() == {}


class TestValidators:
    def test_valid_email(self):
        assert is_valid_email("user@example.com")
        assert not is_valid_email("not-an-email")
        assert not is_valid_email("user@nodomain")

    def test_valid_phone(self):
        assert is_valid_phone("13812345678")
        assert not is_valid_phone("123456789")
        assert not is_valid_phone("23812345678")


class TestCalculateSimilarity:
    def test_identical(self):
        assert calculate_similarity("人工智能专业", "人工智能专业") == 1.0

    def test_different(self):
        assert calculate_similarity("人工智能", "计算机科学") < 1.0

    def test_one_empty(self):
        assert calculate_similarity("", "内容") == 0.0


class TestBatchProcess:
    def test_batching(self):
        items = list(range(10))
        batches = batch_process(items, batch_size=4)
        assert batches == [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9]]

    def test_empty(self):
        assert batch_process([], batch_size=3) == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
