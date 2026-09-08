"""API 计费模块。

覆盖需求文档 2.2.2（调用统计 / 计费管理 / 账单生成）：
- 记录每次 API 调用的路径、状态、耗时
- 按路径统计用量
- 按单价生成账单（单位成本引擎）
"""

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from ..core import get_logger
from ..core.database import DatabaseFactory
from ..models import Document

logger = get_logger("billing")


class UsageLedger:
    """API 用量台账（JSON 持久化）。"""

    PRICE_PER_1K = {  # 示例单价：元 / 次 或 元 / 千token（这里按次计费，简单直观）
        "/api/chat/stream": 0.02,
        "/api/chat": 0.02,
        "/chat/stream": 0.02,
        "/chat/answer": 0.02,
        "default": 0.001,
    }

    def __init__(self, path: Optional[str] = None):
        base = Path(path) if path else Path("data")
        base.mkdir(parents=True, exist_ok=True)
        self._file = base / "billing.json"
        self._load()

    def _load(self) -> None:
        if self._file.exists():
            try:
                self._data = json.loads(self._file.read_text(encoding="utf-8"))
            except Exception:
                self._data = {"records": [], "counters": {}}
        else:
            self._data = {"records": [], "counters": {}}

    def _save(self) -> None:
        try:
            self._file.write_text(
                json.dumps(self._data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except Exception as e:
            logger.warning(f"账单持久化失败: {e}")

    def record(self, path: str, status: int, cost_ms: float) -> None:
        """记录一次调用。"""
        entry = {
            "ts": round(time.time(), 3),
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "path": path,
            "status": status,
            "cost_ms": round(cost_ms, 1),
        }
        self._data["records"].append(entry)
        # 控制台账大小，仅保留最近 5000 条
        if len(self._data["records"]) > 5000:
            self._data["records"] = self._data["records"][-5000:]

        counter = self._data["counters"].setdefault(path, {"count": 0, "err_count": 0})
        counter["count"] += 1
        if status >= 400:
            counter["err_count"] += 1
        self._save()

    def get_stats(self) -> Dict[str, Any]:
        """统计调用次数（分路径）。"""
        return {
            "total_calls": sum(c["count"] for c in self._data["counters"].values()),
            "total_errors": sum(c["err_count"] for c in self._data["counters"].values()),
            "by_path": self._data["counters"],
        }

    def get_usage(self, limit: int = 100) -> List[dict]:
        """最近用量明细。"""
        return self._data["records"][-limit:][::-1]

    def generate_invoice(self) -> Dict[str, Any]:
        """生成账单：按路径用量 × 单价汇总。"""
        items = []
        total_cost = 0.0
        for path, cnt in self._data["counters"].items():
            unit = self.PRICE_PER_1K.get(path, self.PRICE_PER_1K["default"])
            cost = round(cnt["count"] * unit, 4)
            total_cost += cost
            items.append(
                {
                    "path": path,
                    "calls": cnt["count"],
                    "unit_price": unit,
                    "cost": cost,
                }
            )
        items.sort(key=lambda x: x["cost"], reverse=True)
        return {
            "invoice_no": f"INV-{time.strftime('%Y%m%d%H%M%S')}",
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_cost": round(total_cost, 4),
            "currency": "CNY",
            "items": items,
        }


# 全局单例
usage_ledger = UsageLedger()


class UsageMiddleware(BaseHTTPMiddleware):
    """记录每次 API 调用用于计费统计。"""

    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        try:
            response = await call_next(request)
        finally:
            pass
        cost_ms = (time.perf_counter() - start) * 1000
        try:
            usage_ledger.record(request.url.path, getattr(response, "status_code", 200), cost_ms)
        except Exception:
            pass
        return response


def register_usage_middleware(app) -> None:
    """注册用量记录中间件。"""
    app.add_middleware(UsageMiddleware)
    logger.info("API 用量记录中间件已注册")


__all__ = ["UsageLedger", "UsageMiddleware", "usage_ledger", "register_usage_middleware"]
