"""工作流引擎 API。

覆盖需求文档：
- /api/workflows：工作流编排系统（列表 / 创建 / 详情 / 执行 / 删除）——2.1.3 工作流引擎、5.1 接口
- 底层基于 LangGraph，支持 DAG 编排、条件分支（edge.condition）、并行执行。
"""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..core import BaseException, get_logger
from ..workflows import LangGraphEngine, get_langgraph_engine

logger = get_logger(__name__)

router = APIRouter(prefix="/api/workflows", tags=["工作流"])


class NodeSpec(BaseModel):
    """工作流节点定义。"""

    id: str = Field(..., description="节点ID")
    type: str = Field(..., description="节点类型: start/agent/tool/condition/end/parallel")
    name: Optional[str] = None
    config: Dict[str, Any] = Field(default_factory=dict)


class EdgeSpec(BaseModel):
    """工作流边定义。"""

    from_: str = Field(..., alias="from", description="源节点")
    to: str = Field(..., description="目标节点")
    condition: Optional[str] = Field(None, description="条件类型: has_error/needs_review 等")


class WorkflowDefinition(BaseModel):
    """工作流定义（DAG）。"""

    id: str = Field(..., description="工作流ID")
    name: str = Field(..., description="工作流名称")
    description: Optional[str] = ""
    entry: Optional[str] = Field(None, description="入口节点")
    nodes: List[NodeSpec] = Field(default_factory=list)
    edges: List[EdgeSpec] = Field(default_factory=list)


class ExecuteRequest(BaseModel):
    """执行工作流请求。"""

    inputs: Dict[str, Any] = Field(default_factory=dict, description="工作流入参")
    messages: Optional[List[dict]] = Field(default=None, description="初始消息，可选")
    results: Optional[Dict[str, Any]] = Field(default=None, description="初始结果，可选")


# 已注册的工作流定义存储（元数据，供详情返回）
_workflow_store: Dict[str, dict] = {}


def _builtin_node_factories() -> Dict[str, object]:
    """内置节点函数。LangGraph 引擎的节点若未注册会用默认节点，这里显式注册以丰富行为。"""
    import asyncio

    def start(state):
        return {"current_step": "start", "results": {**state.get("results", {})}}

    def run_agent(state):
        return {"current_step": "agent", "results": {**state.get("results", {}), "agent": {"status": "completed"}}}

    def run_tool(state):
        return {"current_step": "tool", "results": {**state.get("results", {}), "tool": {"status": "completed"}}}

    def review(state):
        return {"current_step": "review", "results": {**state.get("results", {}), "review": {"status": "required"}}}

    def end(state):
        return {"current_step": "end", "results": {**state.get("results", {}), "done": True}}

    return {
        "start": start,
        "agent": run_agent,
        "tool": run_tool,
        "review": review,
        "end": end,
        "condition": lambda state: {"current_step": "condition"},
        "parallel": lambda state: {"current_step": "parallel"},
    }


def _ensure_engine() -> LangGraphEngine:
    """初始化引擎：注册内置节点并创建一个示例工作流。"""
    engine = get_langgraph_engine()

    if not _workflow_store:
        for nid, func in _builtin_node_factories().items():
            engine.register_node(nid, func)

        # 示例工作流：问答流程（start -> agent -> 条件分支：审核 / 直接结束）
        demo = {
            "id": "demo_qa",
            "name": "示例问答工作流",
            "description": "演示 DAG 编排与条件分支：start->agent->(needs_review? review : end)->end",
            "entry": "start",
            "nodes": [
                {"id": "start", "type": "start", "name": "开始"},
                {"id": "agent", "type": "agent", "name": "回答生成"},
                {"id": "review", "type": "review", "name": "人工审核"},
                {"id": "end", "type": "end", "name": "结束"},
            ],
            "edges": [
                {"from": "start", "to": "agent"},
                {"from": "agent", "to": "review", "condition": "needs_review"},
                {"from": "agent", "to": "end"},
                {"from": "review", "to": "end"},
            ],
        }
        _workflow_store["demo_qa"] = demo
        engine.create_workflow("demo_qa", demo)

    return engine


def _to_engine_definition(defn: WorkflowDefinition) -> dict:
    """把 API 定义转成 LangGraph 引擎需要的结构。"""
    return {
        "name": defn.name,
        "entry": defn.entry or (defn.nodes[0].id if defn.nodes else None),
        "nodes": [n.model_dump() for n in defn.nodes],
        "edges": [e.model_dump(by_alias=True) for e in defn.edges],
    }


@router.get("", summary="获取工作流列表")
async def list_workflows():
    """列出所有已注册工作流（含示例工作流）。"""
    try:
        engine = _ensure_engine()
        workflows = engine.list_workflows()
        # 补充名称信息
        for wf in workflows:
            meta = _workflow_store.get(wf["id"])
            if meta:
                wf["name"] = meta.get("name", wf["name"])
                wf["description"] = meta.get("description", "")
        return {"status": "success", "data": workflows}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"获取工作流列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("", summary="创建工作流")
async def create_workflow(defn: WorkflowDefinition):
    """创建/注册一个工作流（DAG）。"""
    try:
        engine = _ensure_engine()
        # 注册用到的节点类型（只有内置类型才注册；未知类型由引擎默认节点接管）
        for node in defn.nodes:
            factory = _builtin_node_factories().get(node.type)
            if factory is not None:
                engine.register_node(node.id, factory)
        engine.create_workflow(defn.id, _to_engine_definition(defn))
        _workflow_store[defn.id] = defn.model_dump()
        return {"status": "success", "data": {"id": defn.id, "name": defn.name}}
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"创建工作流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{workflow_id}", summary="获取工作流详情")
async def get_workflow(workflow_id: str):
    """获取工作流定义。"""
    meta = _workflow_store.get(workflow_id)
    if not meta:
        raise HTTPException(status_code=404, detail=f"工作流不存在: {workflow_id}")
    return {"status": "success", "data": meta}


@router.delete("/{workflow_id}", summary="删除工作流")
async def delete_workflow(workflow_id: str):
    """删除工作流。"""
    if workflow_id not in _workflow_store:
        raise HTTPException(status_code=404, detail=f"工作流不存在: {workflow_id}")
    engine = get_langgraph_engine()
    _workflow_store.pop(workflow_id, None)
    engine.workflows.pop(workflow_id, None) if hasattr(engine, "workflows") else None
    return {"status": "success", "message": f"工作流 {workflow_id} 已删除"}


@router.post("/{workflow_id}/execute", summary="执行工作流")
async def execute_workflow(workflow_id: str, request: ExecuteRequest):
    """执行指定工作流，返回执行结果与各节点状态。"""
    try:
        engine = _ensure_engine()
        if workflow_id not in engine.workflows:
            raise HTTPException(status_code=404, detail=f"工作流不存在: {workflow_id}")

        inputs = request.inputs or {}
        if request.messages:
            inputs["messages"] = request.messages
        if request.results:
            inputs["results"] = request.results

        result = await engine.execute_workflow(workflow_id, inputs)

        if result.get("error"):
            return {"status": "error", "data": result}
        return {"status": "success", "data": result}
    except HTTPException:
        raise
    except BaseException:
        raise
    except Exception as e:
        logger.error(f"执行工作流失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
