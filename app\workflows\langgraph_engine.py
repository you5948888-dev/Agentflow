"""LangGraph工作流引擎 (参考DeerFlow)"""

from typing import TypedDict, Annotated, List, Dict, Any, Optional
import operator
from langgraph.graph import StateGraph, END


class WorkflowState(TypedDict):
    """工作流状态"""
    messages: Annotated[List[dict], operator.add]
    current_step: str
    results: Dict[str, Any]
    error: Optional[str]


class LangGraphEngine:
    """LangGraph工作流引擎 (参考DeerFlow)"""
    
    def __init__(self):
        self.workflows: Dict[str, Any] = {}
        self.nodes: Dict[str, callable] = {}
    
    def register_node(self, node_id: str, node_func: callable):
        """注册节点函数"""
        self.nodes[node_id] = node_func
    
    def create_workflow(self, workflow_id: str, definition: dict):
        """创建工作流"""
        # 创建状态图
        workflow = StateGraph(WorkflowState)
        
        # 添加节点
        for node in definition.get("nodes", []):
            node_id = node["id"]
            if node_id in self.nodes:
                workflow.add_node(node_id, self.nodes[node_id])
            else:
                # 创建默认节点
                workflow.add_node(node_id, self._create_default_node(node))
        
        # 添加边
        for edge in definition.get("edges", []):
            source = edge["from"]
            target = edge["to"]
            
            if "condition" in edge:
                # 条件边
                workflow.add_conditional_edges(
                    source,
                    self._create_condition(edge["condition"]),
                    edge.get("targets", {True: target, False: END})
                )
            else:
                # 普通边
                workflow.add_edge(source, target)
        
        # 设置入口
        entry = definition.get("entry")
        if entry:
            workflow.set_entry_point(entry)
        
        # 编译
        self.workflows[workflow_id] = workflow.compile()
    
    def _create_default_node(self, node_config: dict):
        """创建默认节点"""
        node_type = node_config.get("type", "default")
        
        async def default_node(state: WorkflowState):
            """默认节点处理"""
            return {
                "current_step": node_config["id"],
                "results": {
                    **state.get("results", {}),
                    node_config["id"]: {
                        "status": "completed",
                        "type": node_type,
                    }
                },
                "messages": state.get("messages", []) + [
                    {"role": "system", "content": f"执行节点: {node_config['id']}"}
                ],
            }
        
        return default_node
    
    def _create_condition(self, condition: str):
        """创建条件函数"""
        def condition_func(state: WorkflowState):
            """条件判断"""
            # 这里可以实现复杂的条件逻辑
            # 简单示例：检查当前步骤
            if condition == "has_error":
                return state.get("error") is not None
            elif condition == "needs_review":
                return state.get("current_step") == "review"
            return True
        
        return condition_func
    
    async def execute_workflow(self, workflow_id: str, inputs: dict) -> dict:
        """执行工作流"""
        if workflow_id not in self.workflows:
            return {"error": f"工作流不存在: {workflow_id}"}
        
        app = self.workflows[workflow_id]
        
        # 初始化状态
        initial_state = {
            "messages": inputs.get("messages", []),
            "current_step": "start",
            "results": inputs.get("results", {}),
            "error": None,
        }
        
        try:
            # 执行工作流
            result = await app.ainvoke(initial_state)
            return result
        except Exception as e:
            return {"error": str(e)}
    
    def list_workflows(self) -> List[dict]:
        """列出所有工作流"""
        return [
            {"id": wf_id, "name": wf_id}
            for wf_id in self.workflows.keys()
        ]


# 全局工作流引擎实例
_engine = None


def get_langgraph_engine() -> LangGraphEngine:
    """获取LangGraph引擎实例"""
    global _engine
    if _engine is None:
        _engine = LangGraphEngine()
    return _engine
