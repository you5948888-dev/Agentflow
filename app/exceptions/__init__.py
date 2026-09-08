"""异常处理系统"""

from typing import Any, Dict, Optional


class AgentFlowException(Exception):
    """AgentFlow基础异常"""

    def __init__(self, message: str, code: str = "UNKNOWN", details: Dict[str, Any] = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "error": self.code,
            "message": self.message,
            "details": self.details,
        }


# ============================================================
# Agent相关异常
# ============================================================


class AgentException(AgentFlowException):
    """Agent异常基类"""

    pass


class AgentNotFoundError(AgentException):
    """Agent未找到"""

    def __init__(self, agent_id: str):
        super().__init__(
            message=f"Agent未找到: {agent_id}",
            code="AGENT_NOT_FOUND",
            details={"agent_id": agent_id},
        )


class AgentExecutionError(AgentException):
    """Agent执行错误"""

    def __init__(self, agent_id: str, error: str):
        super().__init__(
            message=f"Agent执行失败: {agent_id} - {error}",
            code="AGENT_EXECUTION_ERROR",
            details={"agent_id": agent_id, "error": error},
        )


class AgentTimeoutError(AgentException):
    """Agent超时"""

    def __init__(self, agent_id: str, timeout: int):
        super().__init__(
            message=f"Agent执行超时: {agent_id} ({timeout}秒)",
            code="AGENT_TIMEOUT",
            details={"agent_id": agent_id, "timeout": timeout},
        )


# ============================================================
# 任务相关异常
# ============================================================


class TaskException(AgentFlowException):
    """任务异常基类"""

    pass


class TaskNotFoundError(TaskException):
    """任务未找到"""

    def __init__(self, task_id: str):
        super().__init__(
            message=f"任务未找到: {task_id}",
            code="TASK_NOT_FOUND",
            details={"task_id": task_id},
        )


class TaskDependencyError(TaskException):
    """任务依赖错误"""

    def __init__(self, task_id: str, dependency: str):
        super().__init__(
            message=f"任务依赖错误: {task_id} 依赖 {dependency}",
            code="TASK_DEPENDENCY_ERROR",
            details={"task_id": task_id, "dependency": dependency},
        )


class TaskExecutionError(TaskException):
    """任务执行错误"""

    def __init__(self, task_id: str, error: str):
        super().__init__(
            message=f"任务执行失败: {task_id} - {error}",
            code="TASK_EXECUTION_ERROR",
            details={"task_id": task_id, "error": error},
        )


# ============================================================
# 工具/Skill相关异常
# ============================================================


class SkillException(AgentFlowException):
    """Skill异常基类"""

    pass


class SkillNotFoundError(SkillException):
    """Skill未找到"""

    def __init__(self, skill_name: str):
        super().__init__(
            message=f"Skill未找到: {skill_name}",
            code="SKILL_NOT_FOUND",
            details={"skill_name": skill_name},
        )


class SkillExecutionError(SkillException):
    """Skill执行错误"""

    def __init__(self, skill_name: str, error: str):
        super().__init__(
            message=f"Skill执行失败: {skill_name} - {error}",
            code="SKILL_EXECUTION_ERROR",
            details={"skill_name": skill_name, "error": error},
        )


class SkillParameterError(SkillException):
    """Skill参数错误"""

    def __init__(self, skill_name: str, param: str, error: str):
        super().__init__(
            message=f"Skill参数错误: {skill_name}.{param} - {error}",
            code="SKILL_PARAMETER_ERROR",
            details={"skill_name": skill_name, "param": param, "error": error},
        )


# ============================================================
# 工作流相关异常
# ============================================================


class WorkflowException(AgentFlowException):
    """工作流异常基类"""

    pass


class WorkflowNotFoundError(WorkflowException):
    """工作流未找到"""

    def __init__(self, workflow_id: str):
        super().__init__(
            message=f"工作流未找到: {workflow_id}",
            code="WORKFLOW_NOT_FOUND",
            details={"workflow_id": workflow_id},
        )


class WorkflowExecutionError(WorkflowException):
    """工作流执行错误"""

    def __init__(self, workflow_id: str, error: str):
        super().__init__(
            message=f"工作流执行失败: {workflow_id} - {error}",
            code="WORKFLOW_EXECUTION_ERROR",
            details={"workflow_id": workflow_id, "error": error},
        )


class WorkflowCycleError(WorkflowException):
    """工作流循环错误"""

    def __init__(self, workflow_id: str):
        super().__init__(
            message=f"工作流存在循环依赖: {workflow_id}",
            code="WORKFLOW_CYCLE_ERROR",
            details={"workflow_id": workflow_id},
        )


# ============================================================
# 模型相关异常
# ============================================================


class ModelException(AgentFlowException):
    """模型异常基类"""

    pass


class ModelNotFoundError(ModelException):
    """模型未找到"""

    def __init__(self, model_name: str):
        super().__init__(
            message=f"模型未找到: {model_name}",
            code="MODEL_NOT_FOUND",
            details={"model_name": model_name},
        )


class ModelAPIError(ModelException):
    """模型API错误"""

    def __init__(self, provider: str, error: str):
        super().__init__(
            message=f"模型API错误: {provider} - {error}",
            code="MODEL_API_ERROR",
            details={"provider": provider, "error": error},
        )


class ModelRateLimitError(ModelException):
    """模型速率限制"""

    def __init__(self, provider: str, retry_after: int = None):
        super().__init__(
            message=f"模型速率限制: {provider}",
            code="MODEL_RATE_LIMIT",
            details={"provider": provider, "retry_after": retry_after},
        )


# ============================================================
# 配置相关异常
# ============================================================


class ConfigException(AgentFlowException):
    """配置异常基类"""

    pass


class ConfigNotFoundError(ConfigException):
    """配置未找到"""

    def __init__(self, config_path: str):
        super().__init__(
            message=f"配置文件未找到: {config_path}",
            code="CONFIG_NOT_FOUND",
            details={"config_path": config_path},
        )


class ConfigParseError(ConfigException):
    """配置解析错误"""

    def __init__(self, config_path: str, error: str):
        super().__init__(
            message=f"配置解析失败: {config_path} - {error}",
            code="CONFIG_PARSE_ERROR",
            details={"config_path": config_path, "error": error},
        )


# ============================================================
# 认证相关异常
# ============================================================


class AuthException(AgentFlowException):
    """认证异常基类"""

    pass


class AuthenticationError(AuthException):
    """认证失败"""

    def __init__(self, message: str = "认证失败"):
        super().__init__(message=message, code="AUTHENTICATION_ERROR")


class AuthorizationError(AuthException):
    """授权失败"""

    def __init__(self, message: str = "无权限访问"):
        super().__init__(message=message, code="AUTHORIZATION_ERROR")


class APIKeyError(AuthException):
    """API密钥错误"""

    def __init__(self, provider: str):
        super().__init__(
            message=f"API密钥无效或未配置: {provider}",
            code="API_KEY_ERROR",
            details={"provider": provider},
        )
