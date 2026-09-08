"""API 接口测试。

基于 FastAPI TestClient 真实打通「路由 → 服务 → 数据库」链路：
- 使用独立临时 SQLite 数据库（通过 DATABASE_URL 注入），不污染开发库；
- TestClient 作为上下文管理器使用，触发应用 lifespan，完成建表与默认管理员初始化。
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    """提供初始化完成的测试客户端（模块级共享一个临时库）。"""
    import os

    db_path = tmp_path_factory.mktemp("api_db") / "test_api.db"
    old_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path.as_posix()}"

    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c:
        yield c

    if old_url is None:
        os.environ.pop("DATABASE_URL", None)
    else:
        os.environ["DATABASE_URL"] = old_url


class TestSystemEndpoints:
    """系统级端点。"""

    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] in ("healthy", "unhealthy")
        assert "checks" in body

    def test_info(self, client):
        resp = client.get("/info")
        assert resp.status_code == 200
        assert "name" in resp.json()

    def test_api_info(self, client):
        resp = client.get("/api/info")
        assert resp.status_code == 200
        assert resp.json()["name"] == "AgentFlow"

    def test_kb_status(self, client):
        resp = client.get("/api/kb/status")
        assert resp.status_code == 200
        assert "document_count" in resp.json()

    def test_prometheus_metrics(self, client):
        resp = client.get("/metrics/prometheus")
        assert resp.status_code == 200
        assert "text/plain" in resp.headers["content-type"]


class TestConversationAPI:
    """对话管理全链路：创建 → 列表 → 详情 → 消息 → 改标题 → 删除。"""

    def test_conversation_crud_flow(self, client):
        # 创建
        resp = client.post("/api/conversations", json={"title": "API测试对话"})
        assert resp.status_code == 200
        conv = resp.json()["data"]
        conv_id = conv["id"]
        assert conv["title"] == "API测试对话"

        # 列表包含新对话
        resp = client.get("/api/conversations", params={"limit": 100})
        assert resp.status_code == 200
        ids = [c["id"] for c in resp.json()["data"]]
        assert conv_id in ids

        # 添加消息
        resp = client.post(
            f"/api/conversations/{conv_id}/messages",
            json={"role": "user", "content": "你好"},
        )
        assert resp.status_code == 200

        # 消息历史
        resp = client.get(f"/api/conversations/{conv_id}/messages")
        assert resp.status_code == 200
        messages = resp.json()["data"]
        assert any(m["content"] == "你好" for m in messages)

        # 更新标题
        resp = client.put(
            f"/api/conversations/{conv_id}/title",
            json={"title": "改名后的对话"},
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["title"] == "改名后的对话"

        # 详情
        resp = client.get(f"/api/conversations/{conv_id}")
        assert resp.status_code == 200

        # 删除
        resp = client.delete(f"/api/conversations/{conv_id}")
        assert resp.status_code == 200

    def test_create_conversation_default_title(self, client):
        resp = client.post("/api/conversations", json={})
        assert resp.status_code == 200
        assert resp.json()["data"]["title"] == "新对话"

    def test_add_message_invalid_role_rejected(self, client):
        conv = client.post("/api/conversations", json={}).json()["data"]
        resp = client.post(
            f"/api/conversations/{conv['id']}/messages",
            json={"role": "hacker", "content": "x"},
        )
        assert resp.status_code == 422


class TestFeedbackAPI:
    """反馈与推荐接口。"""

    def test_feedback_flow(self, client):
        # 先造一条消息作为反馈对象
        conv = client.post("/api/conversations", json={}).json()["data"]
        msg = client.post(
            f"/api/conversations/{conv['id']}/messages",
            json={"role": "assistant", "content": "测试回答"},
        ).json()["data"]

        # 提交评分反馈
        resp = client.post(
            "/api/feedbacks",
            json={"message_id": msg["id"], "rating": 5, "comment": "很有帮助"},
        )
        assert resp.status_code == 200

        # 统计
        resp = client.get("/api/feedbacks/statistics")
        assert resp.status_code == 200
        stats = resp.json()["data"]
        assert stats["total_count"] >= 1

        # 最近反馈
        resp = client.get("/api/feedbacks/recent", params={"limit": 10})
        assert resp.status_code == 200
        assert len(resp.json()["data"]) >= 1

    def test_feedback_invalid_rating_rejected(self, client):
        resp = client.post("/api/feedbacks", json={"message_id": 1, "rating": 9})
        assert resp.status_code == 422

    def test_recommendations(self, client):
        resp = client.get("/api/recommendations", params={"limit": 3})
        assert resp.status_code == 200
        assert isinstance(resp.json()["data"], list)


class TestKnowledgeBaseAPI:
    """知识库接口（空库场景下也应正常响应）。"""

    def test_documents_list(self, client):
        resp = client.get("/api/knowledge-base/documents")
        assert resp.status_code == 200
        assert isinstance(resp.json()["data"], list)

    def test_statistics(self, client):
        resp = client.get("/api/knowledge-base/statistics")
        assert resp.status_code == 200
        assert "total_documents" in resp.json()["data"]


class TestEvaluationAndEnterpriseAPI:
    """评估与企业级只读接口。"""

    def test_evaluation_metrics(self, client):
        resp = client.get("/api/evaluation/metrics")
        assert resp.status_code == 200

    def test_enterprise_metrics(self, client):
        resp = client.get("/api/enterprise/metrics")
        assert resp.status_code == 200

    def test_enterprise_health(self, client):
        resp = client.get("/api/enterprise/health")
        assert resp.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
