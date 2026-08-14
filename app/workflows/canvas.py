"""可视化工作流组件 (借鉴Langflow/Flowise)"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum


class NodeType(Enum):
    """节点类型"""
    START = "start"
    END = "end"
    AGENT = "agent"
    TOOL = "tool"
    CONDITION = "condition"
    PARALLEL = "parallel"
    INPUT = "input"
    OUTPUT = "output"
    LLM = "llm"
    RETRIEVER = "retriever"
    TRANSFORMER = "transformer"


@dataclass
class NodePort:
    """节点端口"""
    name: str
    type: str  # input / output
    data_type: str = "any"  # string, number, boolean, any


@dataclass
class NodeDefinition:
    """节点定义"""
    type: NodeType
    name: str
    description: str
    category: str
    inputs: List[NodePort] = field(default_factory=list)
    outputs: List[NodePort] = field(default_factory=list)
    config: Dict[str, Any] = field(default_factory=dict)
    icon: str = ""


@dataclass
class NodeInstance:
    """节点实例"""
    id: str
    type: NodeType
    position: Dict[str, float] = field(default_factory=lambda: {"x": 0, "y": 0})
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Edge:
    """连接边"""
    id: str
    source_node: str
    source_port: str
    target_node: str
    target_port: str


class WorkflowCanvas:
    """工作流画布 (借鉴Langflow/Flowise)
    
    功能：
    1. 节点管理
    2. 边管理
    3. 布局计算
    4. 序列化/反序列化
    """
    
    def __init__(self):
        self.nodes: Dict[str, NodeInstance] = {}
        self.edges: Dict[str, Edge] = {}
        self.node_definitions: Dict[str, NodeDefinition] = {}
        self._register_default_nodes()
    
    def _register_default_nodes(self):
        """注册默认节点"""
        default_nodes = [
            NodeDefinition(
                type=NodeType.START,
                name="开始",
                description="工作流开始节点",
                category="基础",
                outputs=[NodePort(name="output", type="output")],
                icon="play",
            ),
            NodeDefinition(
                type=NodeType.END,
                name="结束",
                description="工作流结束节点",
                category="基础",
                inputs=[NodePort(name="input", type="input")],
                icon="stop",
            ),
            NodeDefinition(
                type=NodeType.AGENT,
                name="Agent",
                description="AI Agent节点",
                category="智能体",
                inputs=[
                    NodePort(name="input", type="input"),
                    NodePort(name="context", type="input"),
                ],
                outputs=[NodePort(name="output", type="output")],
                config={"agent_id": "", "role": ""},
                icon="robot",
            ),
            NodeDefinition(
                type=NodeType.LLM,
                name="LLM",
                description="大语言模型节点",
                category="模型",
                inputs=[NodePort(name="prompt", type="input")],
                outputs=[NodePort(name="response", type="output")],
                config={"model": "", "temperature": 0.7},
                icon="brain",
            ),
            NodeDefinition(
                type=NodeType.TOOL,
                name="工具",
                description="工具执行节点",
                category="工具",
                inputs=[NodePort(name="input", type="input")],
                outputs=[NodePort(name="output", type="output")],
                config={"tool_name": ""},
                icon="wrench",
            ),
            NodeDefinition(
                type=NodeType.CONDITION,
                name="条件",
                description="条件判断节点",
                category="逻辑",
                inputs=[NodePort(name="input", type="input")],
                outputs=[
                    NodePort(name="true", type="output"),
                    NodePort(name="false", type="output"),
                ],
                config={"condition": ""},
                icon="branch",
            ),
            NodeDefinition(
                type=NodeType.RETRIEVER,
                name="检索",
                description="知识库检索节点",
                category="RAG",
                inputs=[NodePort(name="query", type="input")],
                outputs=[NodePort(name="results", type="output")],
                config={"top_k": 5},
                icon="search",
            ),
        ]
        
        for node_def in default_nodes:
            self.node_definitions[node_def.type.value] = node_def
    
    def add_node(self, node_id: str, node_type: NodeType, position: Dict[str, float] = None, config: Dict[str, Any] = None) -> NodeInstance:
        """添加节点"""
        node = NodeInstance(
            id=node_id,
            type=node_type,
            position=position or {"x": 0, "y": 0},
            config=config or {},
        )
        self.nodes[node_id] = node
        return node
    
    def remove_node(self, node_id: str):
        """删除节点"""
        if node_id in self.nodes:
            del self.nodes[node_id]
        
        # 删除相关边
        edge_ids = [
            e.id for e in self.edges.values()
            if e.source_node == node_id or e.target_node == node_id
        ]
        for edge_id in edge_ids:
            del self.edges[edge_id]
    
    def add_edge(self, edge_id: str, source_node: str, source_port: str, target_node: str, target_port: str) -> Edge:
        """添加边"""
        edge = Edge(
            id=edge_id,
            source_node=source_node,
            source_port=source_port,
            target_node=target_node,
            target_port=target_port,
        )
        self.edges[edge_id] = edge
        return edge
    
    def remove_edge(self, edge_id: str):
        """删除边"""
        if edge_id in self.edges:
            del self.edges[edge_id]
    
    def get_node_definition(self, node_type: NodeType) -> Optional[NodeDefinition]:
        """获取节点定义"""
        return self.node_definitions.get(node_type.value)
    
    def list_node_definitions(self) -> List[NodeDefinition]:
        """列出所有节点定义"""
        return list(self.node_definitions.values())
    
    def get_node_inputs(self, node_id: str) -> List[Edge]:
        """获取节点的输入边"""
        return [e for e in self.edges.values() if e.target_node == node_id]
    
    def get_node_outputs(self, node_id: str) -> List[Edge]:
        """获取节点的输出边"""
        return [e for e in self.edges.values() if e.source_node == node_id]
    
    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典"""
        return {
            "nodes": [
                {
                    "id": n.id,
                    "type": n.type.value,
                    "position": n.position,
                    "config": n.config,
                }
                for n in self.nodes.values()
            ],
            "edges": [
                {
                    "id": e.id,
                    "source": e.source_node,
                    "sourcePort": e.source_port,
                    "target": e.target_node,
                    "targetPort": e.target_port,
                }
                for e in self.edges.values()
            ],
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'WorkflowCanvas':
        """从字典反序列化"""
        canvas = cls()
        
        for node_data in data.get("nodes", []):
            canvas.add_node(
                node_id=node_data["id"],
                node_type=NodeType(node_data["type"]),
                position=node_data.get("position"),
                config=node_data.get("config"),
            )
        
        for edge_data in data.get("edges", []):
            canvas.add_edge(
                edge_id=edge_data["id"],
                source_node=edge_data["source"],
                source_port=edge_data["sourcePort"],
                target_node=edge_data["target"],
                target_port=edge_data["targetPort"],
            )
        
        return canvas


_workflow_canvas = None


def get_workflow_canvas() -> WorkflowCanvas:
    """获取全局工作流画布"""
    global _workflow_canvas
    if _workflow_canvas is None:
        _workflow_canvas = WorkflowCanvas()
    return _workflow_canvas
