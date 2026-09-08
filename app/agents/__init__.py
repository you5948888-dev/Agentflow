"""智能体模块。

提供多智能体架构（借鉴CrewAI、AutoGen、LangGraph）：
- Agent角色系统 (crew_agent.py)
- 任务系统 (task.py)
- Crew协作系统 (crew.py)
- 对话式协作 (conversation.py)
- 工作流引擎 (workflows/)
"""

# 原有Agent
from .base_agent import AgentRole, BaseAgent, DocAnalyzerAgent, QAAgent, RecommenderAgent, ReviewerAgent
from .coder import CoderAgent

# 借鉴AutoGen
from .conversation import (
    ConversationAgent,
    GroupChat,
    Message,
    UserProxyAgent,
)
from .coordinator import AgentCoordinator, get_coordinator
from .crew import Crew, CrewProcess, create_crew

# 借鉴CrewAI
from .crew_agent import (
    ANALYST_TEMPLATE,
    CODER_TEMPLATE,
    RESEARCHER_TEMPLATE,
    REVIEWER_TEMPLATE,
    WRITER_TEMPLATE,
    Agent,
    AgentConfig,
)
from .crew_agent import AgentRole as CrewAgentRole
from .crew_agent import create_agent_from_template
from .executor import ExecutorAgent
from .function_calling_agent import FunctionCallingAgent, run_function_calling_agent
from .planner import PlannerAgent
from .researcher import ResearcherAgent
from .researcher_v2 import ResearcherAgentV2
from .reviewer import ReviewerAgent as ReviewerAgentV2
from .router import AgentRouter
from .task import Task, TaskManager, TaskStatus

__all__ = [
    # 原有Agent
    "BaseAgent",
    "AgentRole",
    "QAAgent",
    "DocAnalyzerAgent",
    "RecommenderAgent",
    "ReviewerAgent",
    "AgentCoordinator",
    "get_coordinator",
    "AgentRouter",
    "FunctionCallingAgent",
    "run_function_calling_agent",
    "PlannerAgent",
    "ExecutorAgent",
    "ReviewerAgentV2",
    "ResearcherAgent",
    "ResearcherAgentV2",
    "CoderAgent",
    # 借鉴CrewAI
    "Agent",
    "AgentConfig",
    "CrewAgentRole",
    "RESEARCHER_TEMPLATE",
    "WRITER_TEMPLATE",
    "REVIEWER_TEMPLATE",
    "CODER_TEMPLATE",
    "ANALYST_TEMPLATE",
    "create_agent_from_template",
    "Task",
    "TaskStatus",
    "TaskManager",
    "Crew",
    "CrewProcess",
    "create_crew",
    # 借鉴AutoGen
    "ConversationAgent",
    "UserProxyAgent",
    "GroupChat",
    "Message",
]
