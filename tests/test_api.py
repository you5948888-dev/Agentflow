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

    def test_document_not_found_returns_404(self, client):
        """领域 NotFound 异常应穿透 API 兜底，由全局处理器映射为 404。"""
        resp = client.get("/api/knowledge-base/documents/99999999")
        assert resp.status_code == 404
        assert "不存在" in resp.json()["message"]

    def test_upload_unsupported_extension_rejected(self, client):
        resp = client.post(
            "/api/knowledge-base/upload",
            files={"files": ("evil.exe", b"MZ", "application/octet-stream")},
        )
        assert resp.status_code == 400
        assert "不支持的文件类型" in resp.json()["message"]

    def test_upload_empty_file_rejected(self, client):
        resp = client.post(
            "/api/knowledge-base/upload",
            files={"files": ("empty.txt", b"", "text/plain")},
        )
        assert resp.status_code == 400
        assert "文件为空" in resp.json()["message"]

    def test_upload_txt_flow(self, client, tmp_path, monkeypatch):
        """上传 → 落盘建 pending 记录 → （桩掉的）后台入库 → 列表可见 → 删除。"""
        # 落盘目录指向临时路径，不污染真实知识库
        monkeypatch.setattr("app.rag.indexing.UPLOAD_DIR", tmp_path)
        # TestClient 会同步执行 BackgroundTasks；真实入库依赖本地 embedding 模型，
        # 这里桩掉只验证「上传 → 记录 → 任务派发」链路
        ingested = []
        monkeypatch.setattr(
            "app.services.knowledge_base_service.KnowledgeBaseService.ingest_documents",
            staticmethod(lambda ids: ingested.extend(ids)),
        )

        resp = client.post(
            "/api/knowledge-base/upload",
            files={"files": ("测试文档.txt", "第一章 测试内容".encode("utf-8"), "text/plain")},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "success"
        doc = body["data"][0]
        assert doc["file_name"] == "测试文档.txt"
        assert doc["status"] == "pending"
        assert doc["file_size"] > 0
        # 后台任务已派发并执行（桩）
        assert ingested == [doc["id"]]
        # 文件真实落盘到临时目录
        assert (tmp_path / "测试文档.txt").exists()

        # 列表中可见
        resp = client.get("/api/knowledge-base/documents", params={"limit": 100})
        assert doc["id"] in [d["id"] for d in resp.json()["data"]]

        # 详情
        resp = client.get(f"/api/knowledge-base/documents/{doc['id']}")
        assert resp.status_code == 200
        assert resp.json()["data"]["file_name"] == "测试文档.txt"

        # 删除（连同临时文件一起清理）
        resp = client.delete(f"/api/knowledge-base/documents/{doc['id']}")
        assert resp.status_code == 200
        assert not (tmp_path / "测试文档.txt").exists()

    def test_upload_same_name_gets_unique_suffix(self, client, tmp_path, monkeypatch):
        monkeypatch.setattr("app.rag.indexing.UPLOAD_DIR", tmp_path)
        monkeypatch.setattr(
            "app.services.knowledge_base_service.KnowledgeBaseService.ingest_documents",
            staticmethod(lambda ids: None),
        )
        content = "内容".encode("utf-8")
        resp1 = client.post("/api/knowledge-base/upload", files={"files": ("a.txt", content, "text/plain")})
        resp2 = client.post("/api/knowledge-base/upload", files={"files": ("a.txt", content, "text/plain")})
        assert resp1.status_code == 200 and resp2.status_code == 200
        name1 = resp1.json()["data"][0]["file_name"]
        name2 = resp2.json()["data"][0]["file_name"]
        assert name1 != name2  # 第二次上传同名文件应自动加哈希后缀，不覆盖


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
