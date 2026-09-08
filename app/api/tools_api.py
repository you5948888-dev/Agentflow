"""工具系统与工具市场 API。

覆盖需求文档：
- /api/tools：工具注册表（列表 / 详情 / Schema / 执行）——2.1.2 工具系统、5.1 接口
- /api/marketplace：工具市场（列表 / 搜索 / 安装 / 卸载）——2.1.2 工具市场
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..core import BaseException, get_logger
from ..tools.marketplace import ToolMarketplace
from ..tools.registry import get_tool_manager, get_tool_registry

logger = get_logger(__name__)

router = APIRouter(prefix="/api/tools", tags=["工具系统"])

marketplace_router = APIRouter(prefix="/api/marketplace", tags=["工具市场"])


def get_marketplace() -> ToolMarketplace:
    """获取（单例）工具市场实例，并注入内置工具。"""
    manager = get_tool_manager()
    registry = manager.registry if hasattr(manager, "registry") else get_tool_registry()

    global _marketplace
    if _marketplace is None:
        _marketplace = ToolMarketplace(registry)
        for name, tool in registry.get_all_tools().items():
            _marketplace.register_tool(
                name,
                {
                    "id": name,
                    "name": tool.name,
                    "description": tool.description,
                    "category": "builtin",
                    "installed": True,
                    "version": "1.0.0",
                    "author": "AgentFlow",
                },
            )
    return _marketplace


_marketplace: Optional[ToolMarketplace] = None


class ToolExecuteRequest(BaseModel):
    """工具执行请求。"""

    params: Dict[str, Any] = Field(default_factory=dict, description="工具入参")


class InstallToolRequest(BaseModel):
    """安装/卸载工具请求。"""

    tool_id: str = Field(..., description="工具ID")


# ========== 工具注册表 ==========


@router.get("", summary="获取工具列表")
async def list_tools():
    """列出所有已注册工具及其参数定义。"""
    try:
        return {"status": "success", "data": get_tool_manager().get_all_tools()}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"获取工具列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/schemas", summary="获取 Function Calling 工具 Schema")
async def get_tool_schemas():
    """获取所有工具的 JSON Schema，供 LLM Function Calling 使用。"""
    try:
        return {"status": "success", "data": get_tool_manager().get_schemas()}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"获取工具 Schema 失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{name}", summary="获取工具详情")
async def get_tool(name: str):
    """获取单个工具详情与参数 Schema。"""
    manager = get_tool_manager()
    tool = manager.get_tool(name)
    if tool is None:
        raise HTTPException(status_code=404, detail=f"工具不存在: {name}")
    return {
        "status": "success",
        "data": {
            "name": tool.name,
            "description": tool.description,
            "parameters": [
                {"name": p.name, "type": p.type, "description": p.description, "required": p.required}
                for p in tool.get_parameters()
            ],
        },
    }


@router.post("/{name}/execute", summary="执行工具")
async def execute_tool(name: str, request: ToolExecuteRequest):
    """执行指定工具，返回执行结果。"""
    try:
        manager = get_tool_manager()
        if manager.get_tool(name) is None:
            raise HTTPException(status_code=404, detail=f"工具不存在: {name}")
        result = manager.execute_tool(name, **request.params)
        return {"status": "success", "data": {"name": name, "result": result}}
    except HTTPException:
        raise
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"执行工具 {name} 失败: {e}")
        raise HTTPException(status_code=500, detail=f"执行工具失败: {e}")


# ========== 工具市场 ==========


@marketplace_router.get("", summary="获取工具市场列表")
async def marketplace_list(category: Optional[str] = Query(None, description="分类过滤")):
    """列出工具市场中的工具。"""
    try:
        return {"status": "success", "data": get_marketplace().list_tools(category)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@marketplace_router.get("/search", summary="搜索工具")
async def marketplace_search(q: str = Query(..., description="搜索关键词")):
    """按名称/描述搜索工具。"""
    try:
        return {"status": "success", "data": get_marketplace().search_tools(q)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@marketplace_router.post("/install", summary="安装工具")
async def marketplace_install(request: InstallToolRequest):
    """安装市场工具到本地注册表。"""
    try:
        ok = get_marketplace().install_tool(request.tool_id)
        if not ok:
            raise HTTPException(status_code=404, detail=f"市场中不存在工具: {request.tool_id}")
        return {"status": "success", "message": f"工具 {request.tool_id} 已安装"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@marketplace_router.post("/uninstall", summary="卸载工具")
async def marketplace_uninstall(request: InstallToolRequest):
    """卸载工具。"""
    try:
        ok = get_marketplace().uninstall_tool(request.tool_id)
        if not ok:
            raise HTTPException(status_code=404, detail=f"工具不在市场: {request.tool_id}")
        return {"status": "success", "message": f"工具 {request.tool_id} 已卸载"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
