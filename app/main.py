"""AgentFlow 主应用。

启动时：
1. 初始化数据库（建表 + 默认管理员）
2. 挂载全部 API 路由（认证 / 对话 / 问答 / 反馈推荐 / 知识库 / 智能体 / 高级功能 / 评估 / 监控 / 模型切换）
"""

import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

# 以 `python app/main.py` 直接运行时，sys.path[0] 是 app/ 目录而不是项目根目录，
# 导致 `import app.*` 找不到 app 包。这里把项目根目录补进 sys.path，保证两种运行方式都可用。
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

# 加载环境变量
load_dotenv()

from app.core import DatabaseFactory, get_logger
from app.models import User

logger = get_logger("main")

# ============ 启动生命周期 ============


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭钩子。"""
    init_database_on_startup()
    yield
    DatabaseFactory.close()
    logger.info("应用已关闭")


def init_database_on_startup() -> None:
    """初始化数据库并保证默认管理员存在。"""
    try:
        # 确保 data 目录存在
        data_dir = Path("data")
        data_dir.mkdir(parents=True, exist_ok=True)

        # 加载数据库 URL（默认 sqlite:///data/agentflow.db）
        database_url = os.getenv(
            "DATABASE_URL",
            "{}:///{}".format("sqlite", (data_dir / "agentflow.db").as_posix().lstrip("/")),
        )
        DatabaseFactory.initialize(database_url)
        DatabaseFactory.create_tables()

        # 保证默认管理员存在（注册登录可直接使用 admin / admin123）
        _ensure_default_admin()
        logger.info("数据库初始化完成")
    except Exception as e:  # pragma: no cover
        logger.error(f"数据库初始化失败（应用仍可启动）: {e}")


def _ensure_default_admin() -> None:
    """创建默认管理员账号。"""
    from app.core.auth import AuthService

    try:
        with DatabaseFactory.session_scope() as session:
            admin = session.query(User).filter(User.is_admin.is_(True)).first()
            if admin is None or not admin.hashed_password:
                password_ok = admin is not None and bool(admin.hashed_password)
                if admin is None:
                    admin = User(
                        username="admin",
                        nickname="管理员",
                        is_active=True,
                        is_admin=True,
                    )
                    session.add(admin)
                if not password_ok:
                    admin.hashed_password = AuthService.hash_password("admin123")
                logger.info("确保默认管理员账号: admin / admin123")
    except Exception as e:  # pragma: no cover
        logger.error(f"创建默认管理员失败: {e}")


# ============ 应用实例 ============

app = FastAPI(
    title="AgentFlow",
    description="AI Agent工作流编排平台",
    version="1.0.0",
    lifespan=lifespan,
)

templates = Jinja2Templates(directory=str(Path(__file__).resolve().parents[1] / "templates"))

# ============ 路由挂载 ============

from app.api.advanced_api import router as advanced_router
from app.api.agent_api import router as agent_router
from app.api.auth_api import router as auth_router
from app.api.chat_api import router as chat_router
from app.api.conversation_api import router as conversation_router
from app.api.enterprise_api import router as enterprise_router
from app.api.evaluation_api import router as evaluation_router
from app.api.feedback_api import router as feedback_router
from app.api.knowledge_base_api import router as knowledge_base_router
from app.api.model_api import router as model_router
from app.api.monitor_api import router as monitor_router
from app.api.rag_chat_api import router as rag_chat_router
from app.api.tools_api import marketplace_router
from app.api.tools_api import router as tools_router
from app.api.workflow_api import router as workflow_router

app.include_router(model_router)
app.include_router(agent_router)
app.include_router(monitor_router)
app.include_router(evaluation_router)
app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(conversation_router)
app.include_router(feedback_router)
app.include_router(knowledge_base_router)
app.include_router(advanced_router)
app.include_router(tools_router)
app.include_router(marketplace_router)
app.include_router(workflow_router)
app.include_router(rag_chat_router)
app.include_router(enterprise_router)

# ============ 中间件（限流 + API 计费用量记录）与全局异常处理 ============

from app.enterprise.billing import register_usage_middleware
from app.middleware import register_exception_handlers
from app.middleware.rate_limit import register_rate_limit

# 说明：中间件按注册逆序生效；限流与用量记录互不影响。
register_usage_middleware(app)
register_rate_limit(app)

# 统一异常出口：BaseException → 各自状态码（404/400/...），
# ValueError → 400，其余未捕获异常 → 500 + request_id。
# API 层用 `except BaseException: raise` 把领域异常透传到这里。
register_exception_handlers(app)

# ============ 页面 & 基础接口 ============


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """功能全面的主界面。

    直接读取并返回静态 HTML（不经过 Jinja2 渲染），
    避免页面中大量 JS 模板字符串 `${}`、`{}` 被 Jinja2 误解析。
    """
    index_path = Path(__file__).resolve().parents[1] / "templates" / "index.html"
    return HTMLResponse(
        content=index_path.read_text(encoding="utf-8"),
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/api/info")
async def api_info():
    """系统信息（API 前缀版本）。"""
    return {
        "name": "AgentFlow",
        "version": "1.0.0",
        "description": "AI Agent工作流编排平台",
        "current_provider": os.getenv("AI_PROVIDER", "company_internal"),
    }


@app.get("/api/kb/status")
async def kb_status():
    """知识库状态（只读）：列出文档源目录与向量库信息，不引重依赖。"""
    import importlib.util

    root = Path(__file__).resolve().parents[1]
    kb_dir = root / "knowledge_base"
    vs_dir = root / "vectorstore"

    documents = []
    if kb_dir.exists():
        documents = sorted(p.name for p in kb_dir.rglob("*") if p.is_file())

    has_st = importlib.util.find_spec("sentence_transformers") is not None

    return {
        "knowledge_base_dir": str(kb_dir),
        "document_count": len(documents),
        "documents": documents[:50],
        "vectorstore_dir": str(vs_dir),
        "vectorstore_exists": vs_dir.exists(),
        "rag_ready": has_st and bool(documents),
        "deps": {
            "torch": importlib.util.find_spec("torch") is not None,
            "sentence_transformers": has_st,
        },
    }


@app.get("/metrics/prometheus", tags=["系统监控"])
async def prometheus_metrics():
    """Prometheus 文本格式指标。"""
    try:
        from app.monitoring import get_metrics, get_metrics_content_type

        return Response(content=get_metrics(), media_type=get_metrics_content_type())
    except Exception:
        # 组件缺失时返回 CPU/内存等基础指标
        import psutil

        mem = psutil.virtual_memory()
        body = (
            "# HELP process_cpu_percent CPU usage percent\n"
            "# TYPE process_cpu_percent gauge\n"
            f"process_cpu_percent {psutil.cpu_percent(interval=0.1)}\n"
            "# HELP process_memory_available_bytes Memory available\n"
            "# TYPE process_memory_available_bytes gauge\n"
            f"process_memory_available_bytes {mem.available}\n"
            "# HELP process_memory_total_bytes Memory total\n"
            "# TYPE process_memory_total_bytes gauge\n"
            f"process_memory_total_bytes {mem.total}\n"
        )
        return Response(content=body, media_type="text/plain; version=0.0.4")


if __name__ == "__main__":
    import uvicorn

    # 端口通过环境变量 PORT 配置，默认 8090（优先取 .env）
    port = int(os.getenv("PORT", "8090"))
    uvicorn.run(app, host="0.0.0.0", port=port)
