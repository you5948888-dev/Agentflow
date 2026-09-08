"""核心模块。

提供工程规范的基础组件：
- 日志工厂（LoggerFactory）
- 异常工厂（ExceptionFactory）
- 配置工厂（ConfigFactory）
- 数据库工厂（DatabaseFactory）
- LLM工厂（LLMFactory）
- 缓存工厂（CacheFactory）
- 认证服务（AuthService）
"""

from .config import ConfigFactory, get_config, get_config_section
from .database import Base, DatabaseFactory, get_db_session, init_database
from .exceptions import (
    BaseException,
    BusinessException,
    DatabaseException,
    ErrorCode,
    ExceptionFactory,
    ForbiddenException,
    LLMException,
    NotFoundException,
    RateLimitException,
    RetrievalException,
    UnauthorizedException,
    ValidationException,
)
from .llm_factory import BaseLLM, LLMFactory, LLMProvider, get_llm
from .logger import LoggerFactory, get_logger
from .provider_settings import PROVIDER_DEFAULTS, current_provider, text_settings

__all__ = [
    # 日志
    "LoggerFactory",
    "get_logger",
    # 异常
    "BaseException",
    "BusinessException",
    "NotFoundException",
    "UnauthorizedException",
    "ForbiddenException",
    "RateLimitException",
    "ValidationException",
    "LLMException",
    "RetrievalException",
    "DatabaseException",
    "ExceptionFactory",
    "ErrorCode",
    # 配置
    "ConfigFactory",
    "get_config",
    "get_config_section",
    # 数据库
    "DatabaseFactory",
    "get_db_session",
    "init_database",
    "Base",
    # LLM
    "LLMFactory",
    "get_llm",
    "BaseLLM",
    "LLMProvider",
    # 提供商解析
    "PROVIDER_DEFAULTS",
    "current_provider",
    "text_settings",
    "vision_settings",
]
