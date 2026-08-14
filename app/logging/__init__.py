"""日志系统"""

import os
import sys
import logging
from typing import Optional
from datetime import datetime
from pathlib import Path


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器"""
    
    COLORS = {
        'DEBUG': '\033[36m',     # 青色
        'INFO': '\033[32m',      # 绿色
        'WARNING': '\033[33m',   # 黄色
        'ERROR': '\033[31m',     # 红色
        'CRITICAL': '\033[35m',  # 紫色
    }
    RESET = '\033[0m'
    
    def format(self, record):
        color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f"{color}{record.levelname}{self.RESET}"
        return super().format(record)


class Logger:
    """日志管理器"""
    
    def __init__(
        self,
        name: str = "agentflow",
        level: str = "INFO",
        log_dir: str = "logs",
        console_output: bool = True,
        file_output: bool = True,
    ):
        self.name = name
        self.level = getattr(logging, level.upper(), logging.INFO)
        self.log_dir = Path(log_dir)
        self.console_output = console_output
        self.file_output = file_output
        
        # 创建日志目录
        if self.file_output:
            self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(self.level)
        
        # 避免重复添加handler
        if not self.logger.handlers:
            self._setup_handlers()
    
    def _setup_handlers(self):
        """设置日志处理器"""
        
        # 控制台处理器
        if self.console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(self.level)
            console_formatter = ColoredFormatter(
                '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
                datefmt='%H:%M:%S'
            )
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
        
        # 文件处理器
        if self.file_output:
            # 普通日志文件
            log_file = self.log_dir / f"{self.name}.log"
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(self.level)
            file_formatter = logging.Formatter(
                '%(asctime)s | %(levelname)s | %(name)s | %(module)s:%(funcName)s:%(lineno)d | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
            
            # 错误日志文件
            error_file = self.log_dir / f"{self.name}_error.log"
            error_handler = logging.FileHandler(error_file, encoding='utf-8')
            error_handler.setLevel(logging.ERROR)
            error_handler.setFormatter(file_formatter)
            self.logger.addHandler(error_handler)
    
    def debug(self, message: str, **kwargs):
        """调试日志"""
        self.logger.debug(message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """信息日志"""
        self.logger.info(message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """警告日志"""
        self.logger.warning(message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """错误日志"""
        self.logger.error(message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """严重错误日志"""
        self.logger.critical(message, **kwargs)
    
    def exception(self, message: str, **kwargs):
        """异常日志（包含堆栈信息）"""
        self.logger.exception(message, **kwargs)
    
    def log_agent_action(self, agent_id: str, action: str, details: str = ""):
        """记录Agent操作"""
        self.info(f"[Agent:{agent_id}] {action} {details}")
    
    def log_task_execution(self, task_id: str, status: str, duration: float = None):
        """记录任务执行"""
        duration_str = f" ({duration:.2f}s)" if duration else ""
        self.info(f"[Task:{task_id}] {status}{duration_str}")
    
    def log_skill_usage(self, skill_name: str, params: dict = None):
        """记录Skill使用"""
        params_str = f" params={params}" if params else ""
        self.info(f"[Skill:{skill_name}] 执行{params_str}")
    
    def log_workflow_execution(self, workflow_id: str, node: str, status: str):
        """记录工作流执行"""
        self.info(f"[Workflow:{workflow_id}] 节点:{node} 状态:{status}")


# ============================================================
# 日志装饰器
# ============================================================

def log_execution(logger: Logger = None):
    """执行日志装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            _logger = logger or get_logger()
            func_name = func.__name__
            
            _logger.debug(f"开始执行: {func_name}")
            start_time = datetime.now()
            
            try:
                result = func(*args, **kwargs)
                duration = (datetime.now() - start_time).total_seconds()
                _logger.debug(f"执行完成: {func_name} ({duration:.2f}s)")
                return result
            except Exception as e:
                duration = (datetime.now() - start_time).total_seconds()
                _logger.error(f"执行失败: {func_name} ({duration:.2f}s) - {e}")
                raise
        
        return wrapper
    return decorator


# ============================================================
# 全局日志实例
# ============================================================

_loggers = {}


def get_logger(
    name: str = "agentflow",
    level: str = None,
    log_dir: str = "logs",
    console_output: bool = True,
    file_output: bool = True,
) -> Logger:
    """获取日志实例"""
    global _loggers
    
    if name not in _loggers:
        # 从环境变量获取配置
        level = level or os.getenv("LOG_LEVEL", "INFO")
        log_dir = log_dir or os.getenv("LOG_DIR", "logs")
        
        _loggers[name] = Logger(
            name=name,
            level=level,
            log_dir=log_dir,
            console_output=console_output,
            file_output=file_output,
        )
    
    return _loggers[name]


def setup_logging(
    level: str = "INFO",
    log_dir: str = "logs",
    console_output: bool = True,
    file_output: bool = True,
):
    """设置全局日志配置"""
    return get_logger(
        name="agentflow",
        level=level,
        log_dir=log_dir,
        console_output=console_output,
        file_output=file_output,
    )
