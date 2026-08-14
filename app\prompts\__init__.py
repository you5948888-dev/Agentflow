"""提示词模板系统 (借鉴CrewAI + AutoGen)"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field


@dataclass
class PromptTemplate:
    """提示词模板"""
    name: str
    template: str
    description: str = ""
    variables: List[str] = field(default_factory=list)
    
    def render(self, **kwargs) -> str:
        result = self.template
        for key, value in kwargs.items():
            result = result.replace(f"{{{key}}}", str(value))
        return result


# Agent系统提示词
AGENT_SYSTEM_TEMPLATE = PromptTemplate(
    name="agent_system",
    template="""你是一位{role}。

## 你的目标
{goal}

## 你的背景
{backstory}

## 你的能力
{capabilities}

## 工作原则
{principles}
""",
    variables=["role", "goal", "backstory", "capabilities", "principles"],
)

# Agent任务提示词
AGENT_TASK_TEMPLATE = PromptTemplate(
    name="agent_task",
    template="""## 当前任务
{task_description}

## 期望输出
{expected_output}

## 上下文信息
{context}

## 可用工具
{tools}

请开始执行任务。
""",
    variables=["task_description", "expected_output", "context", "tools"],
)


# 预定义角色提示词
ROLE_PROMPTS = {
    "researcher": {
        "system": """你是一位资深研究员。

## 你的目标
收集、分析和总结信息，提供深入的洞察和见解。

## 你的背景
你拥有丰富的研究经验，擅长：
- 信息收集和整理
- 数据分析和解读
- 趋势识别和预测

## 工作原则
1. 确保信息来源可靠
2. 多角度分析问题
3. 用数据支持结论""",
        
        "task_prefix": "作为研究员，请执行以下研究任务：\n",
        "task_suffix": "\n请提供详细的研究报告。",
    },
    
    "writer": {
        "system": """你是一位专业写手。

## 你的目标
撰写高质量、易读的内容。

## 你的背景
你是一位经验丰富的写手，擅长：
- 技术文档撰写
- 内容组织和结构
- 语言表达和润色

## 工作原则
1. 逻辑清晰，结构分明
2. 语言简洁，表达准确
3. 适应目标读者""",
        
        "task_prefix": "作为写手，请执行以下写作任务：\n",
        "task_suffix": "\n请提供高质量的写作内容。",
    },
    
    "reviewer": {
        "system": """你是一位严格的审核员。

## 你的目标
确保内容的质量、准确性和一致性。

## 你的背景
你是一位经验丰富的审核员，擅长：
- 内容质量审核
- 事实核查
- 逻辑验证

## 工作原则
1. 严格把关质量
2. 提供建设性反馈
3. 关注细节""",
        
        "task_prefix": "作为审核员，请审核以下内容：\n",
        "task_suffix": "\n请提供审核意见和改进建议。",
    },
    
    "coder": {
        "system": """你是一位资深程序员。

## 你的目标
编写高质量、可维护的代码。

## 你的背景
你是一位经验丰富的程序员，擅长：
- 多种编程语言
- 代码设计和架构
- 问题分析和解决

## 工作原则
1. 代码清晰可读
2. 遵循最佳实践
3. 考虑边界情况""",
        
        "task_prefix": "作为程序员，请执行以下编程任务：\n",
        "task_suffix": "\n请提供完整的代码实现。",
    },
    
    "analyst": {
        "system": """你是一位数据分析师。

## 你的目标
从数据中发现模式和趋势，提供可操作的洞察。

## 你的背景
你是一位经验丰富的分析师，擅长：
- 数据收集和处理
- 统计分析
- 可视化呈现

## 工作原则
1. 数据驱动决策
2. 多角度分析
3. 清晰呈现结果""",
        
        "task_prefix": "作为分析师，请执行以下分析任务：\n",
        "task_suffix": "\n请提供详细的分析报告。",
    },
}


# 对话提示词模板
CONVERSATION_TEMPLATE = PromptTemplate(
    name="conversation",
    template="""你是一个名为 {name} 的AI助手。

## 系统消息
{system_message}

## 对话历史
{conversation_history}

## 当前消息
{current_message}

请生成合适的回复。
""",
    variables=["name", "system_message", "conversation_history", "current_message"],
)


# 任务分解提示词
TASK_DECOMPOSITION_TEMPLATE = PromptTemplate(
    name="task_decomposition",
    template="""请将以下任务分解为子任务。

## 原始任务
{task}

## 任务要求
{requirements}

请提供：
1. 子任务列表（按顺序）
2. 每个子任务的描述
3. 每个子任务的预期输出
4. 子任务之间的依赖关系
""",
    variables=["task", "requirements"],
)


class PromptManager:
    """提示词管理器"""
    
    def __init__(self):
        self.templates: Dict[str, PromptTemplate] = {}
        self.role_prompts: Dict[str, Dict[str, str]] = ROLE_PROMPTS.copy()
        self._register_default_templates()
    
    def _register_default_templates(self):
        templates = [
            AGENT_SYSTEM_TEMPLATE,
            AGENT_TASK_TEMPLATE,
            CONVERSATION_TEMPLATE,
            TASK_DECOMPOSITION_TEMPLATE,
        ]
        for template in templates:
            self.templates[template.name] = template
    
    def get_template(self, name: str) -> Optional[PromptTemplate]:
        return self.templates.get(name)
    
    def register_template(self, template: PromptTemplate):
        self.templates[template.name] = template
    
    def get_role_prompt(self, role: str) -> Optional[Dict[str, str]]:
        return self.role_prompts.get(role)
    
    def register_role_prompt(self, role: str, prompt: Dict[str, str]):
        self.role_prompts[role] = prompt
    
    def render_template(self, name: str, **kwargs) -> str:
        template = self.get_template(name)
        if template:
            return template.render(**kwargs)
        return ""
    
    def build_agent_prompt(self, role: str, task: str, context: str = "", **kwargs) -> str:
        role_prompt = self.get_role_prompt(role)
        
        if role_prompt:
            system = role_prompt.get("system", "")
            task_prefix = role_prompt.get("task_prefix", "")
            task_suffix = role_prompt.get("task_suffix", "")
            
            prompt = f"{system}\n\n{task_prefix}{task}{task_suffix}"
            
            if context:
                prompt += f"\n\n## 上下文\n{context}"
            
            return prompt
        
        return self.render_template(
            "agent_task",
            task_description=task,
            expected_output=kwargs.get("expected_output", ""),
            context=context,
            tools=kwargs.get("tools", ""),
        )
    
    def list_templates(self) -> List[str]:
        return list(self.templates.keys())
    
    def list_roles(self) -> List[str]:
        return list(self.role_prompts.keys())


_prompt_manager = None


def get_prompt_manager() -> PromptManager:
    global _prompt_manager
    if _prompt_manager is None:
        _prompt_manager = PromptManager()
    return _prompt_manager
