"""Agent角色系统 (借鉴CrewAI)"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class AgentRole(Enum):
    """Agent角色枚举"""
    RESEARCHER = "researcher"      # 研究员
    WRITER = "writer"              # 写手
    REVIEWER = "reviewer"          # 审核员
    CODER = "coder"                # 程序员
    ANALYST = "analyst"            # 分析师
    PLANNER = "planner"            # 规划师
    EXECUTOR = "executor"          # 执行者
    MANAGER = "manager"            # 管理者


@dataclass
class AgentConfig:
    """Agent配置"""
    role: str                       # 角色名称
    goal: str                       # 目标
    backstory: str                  # 背景故事
    tools: List[Any] = field(default_factory=list)  # 工具列表
    llm: Any = None                 # 语言模型
    verbose: bool = True            # 详细输出
    allow_delegation: bool = True   # 允许委派
    max_iter: int = 10              # 最大迭代次数
    memory: bool = True             # 启用记忆
    cache: bool = True              # 启用缓存


class Agent:
    """智能Agent (借鉴CrewAI)
    
    特点：
    1. 角色定义
    2. 目标导向
    3. 背景故事
    4. 工具集成
    5. 委派能力
    """
    
    def __init__(
        self,
        role: str,
        goal: str,
        backstory: str = "",
        tools: List[Any] = None,
        llm: Any = None,
        verbose: bool = True,
        allow_delegation: bool = True,
        max_iter: int = 10,
        memory: bool = True,
        **kwargs,
    ):
        self.role = role
        self.goal = goal
        self.backstory = backstory or f"你是一位专业的{role}"
        self.tools = tools or []
        self.llm = llm
        self.verbose = verbose
        self.allow_delegation = allow_delegation
        self.max_iter = max_iter
        self.memory = memory
        
        # 记忆系统
        self.short_term_memory = []
        self.long_term_memory = []
        
        # 执行历史
        self.execution_history = []
    
    def execute_task(self, task: 'Task', context: Dict[str, Any] = None) -> str:
        """执行任务"""
        # 构建提示
        prompt = self._build_prompt(task, context)
        
        # 调用LLM
        if self.llm:
            response = self._call_llm(prompt)
        else:
            response = f"[{self.role}] 任务已接收: {task.description}"
        
        # 保存到记忆
        if self.memory:
            self._save_to_memory(task, response)
        
        # 保存执行历史
        self.execution_history.append({
            "task": task.description,
            "response": response,
        })
        
        return response
    
    def _build_prompt(self, task: 'Task', context: Dict[str, Any] = None) -> str:
        """构建提示"""
        prompt = f"""你是一位{self.role}。

## 你的目标
{self.goal}

## 你的背景
{self.backstory}

## 当前任务
{task.description}

## 期望输出
{task.expected_output}
"""
        
        # 添加工具信息
        if self.tools:
            tools_desc = "\n".join([f"- {t.name}: {t.description}" for t in self.tools])
            prompt += f"\n## 可用工具\n{tools_desc}\n"
        
        # 添加上下文
        if context:
            context_desc = "\n".join([f"- {k}: {v}" for k, v in context.items()])
            prompt += f"\n## 上下文信息\n{context_desc}\n"
        
        # 添加记忆
        if self.memory and self.short_term_memory:
            memory_desc = "\n".join([f"- {m}" for m in self.short_term_memory[-5:]])
            prompt += f"\n## 短期记忆\n{memory_desc}\n"
        
        return prompt
    
    def _call_llm(self, prompt: str) -> str:
        """调用LLM"""
        # 这里可以集成不同的LLM
        # 简单实现
        return f"[{self.role}] 已处理任务"
    
    def _save_to_memory(self, task: 'Task', response: str):
        """保存到记忆"""
        memory_item = f"任务: {task.description[:50]}... -> 完成"
        self.short_term_memory.append(memory_item)
        
        # 限制短期记忆大小
        if len(self.short_term_memory) > 10:
            self.long_term_memory.append(self.short_term_memory.pop(0))
    
    def delegate_work(self, task: 'Task', agent: 'Agent') -> str:
        """委派任务给其他Agent"""
        if not self.allow_delegation:
            return f"[{self.role}] 不允许委派任务"
        
        if self.verbose:
            print(f"[{self.role}] 委派任务给 {agent.role}: {task.description[:30]}...")
        
        return agent.execute_task(task)
    
    def get_backstory(self) -> str:
        """获取背景故事"""
        return self.backstory
    
    def __repr__(self) -> str:
        return f"Agent(role='{self.role}', goal='{self.goal[:30]}...')"


# 预定义角色模板
RESEARCHER_TEMPLATE = AgentConfig(
    role="研究员",
    goal="收集、分析和总结信息",
    backstory="你是一位资深研究员，擅长信息收集和分析。你能够从多个来源获取信息，并提供深入的分析和见解。",
    allow_delegation=True,
)

WRITER_TEMPLATE = AgentConfig(
    role="写手",
    goal="撰写高质量的内容",
    backstory="你是一位专业写手，擅长将复杂信息转化为清晰、易懂的内容。你的文章逻辑清晰、表达准确。",
    allow_delegation=False,
)

REVIEWER_TEMPLATE = AgentConfig(
    role="审核员",
    goal="确保内容质量和准确性",
    backstory="你是一位严格的审核员，擅长发现内容中的错误和不一致之处。你确保所有输出都达到高质量标准。",
    allow_delegation=False,
)

CODER_TEMPLATE = AgentConfig(
    role="程序员",
    goal="编写高质量代码",
    backstory="你是一位资深程序员，擅长编写清晰、高效、可维护的代码。你熟悉多种编程语言和最佳实践。",
    allow_delegation=True,
)

ANALYST_TEMPLATE = AgentConfig(
    role="分析师",
    goal="分析数据并提供洞察",
    backstory="你是一位数据分析师，擅长从数据中发现模式和趋势。你能够将复杂数据转化为可操作的洞察。",
    allow_delegation=True,
)


def create_agent_from_template(template: AgentConfig, **kwargs) -> Agent:
    """从模板创建Agent"""
    config = {
        "role": template.role,
        "goal": template.goal,
        "backstory": template.backstory,
        "verbose": template.verbose,
        "allow_delegation": template.allow_delegation,
        "max_iter": template.max_iter,
        "memory": template.memory,
    }
    config.update(kwargs)
    return Agent(**config)
