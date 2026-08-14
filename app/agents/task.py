"""任务系统 (借鉴CrewAI)"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"          # 待处理
    IN_PROGRESS = "in_progress"  # 进行中
    COMPLETED = "completed"      # 已完成
    FAILED = "failed"            # 失败
    BLOCKED = "blocked"          # 阻塞


@dataclass
class Task:
    """任务定义 (借鉴CrewAI)
    
    特点：
    1. 任务描述
    2. 期望输出
    3. 依赖关系
    4. 分配Agent
    """
    
    description: str                                    # 任务描述
    expected_output: str = ""                           # 期望输出
    agent: Any = None                                   # 分配的Agent
    context: List['Task'] = field(default_factory=list) # 依赖任务
    tools: List[Any] = field(default_factory=list)      # 任务工具
    output: str = ""                                    # 实际输出
    status: TaskStatus = TaskStatus.PENDING             # 任务状态
    dependencies: List[str] = field(default_factory=list)  # 依赖任务ID
    
    def __post_init__(self):
        """初始化后处理"""
        if not self.expected_output:
            self.expected_output = f"完成任务: {self.description[:50]}..."
    
    def execute(self, context_data: Dict[str, Any] = None) -> str:
        """执行任务"""
        if not self.agent:
            self.status = TaskStatus.FAILED
            return "错误: 未分配Agent"
        
        # 更新状态
        self.status = TaskStatus.IN_PROGRESS
        
        # 收集上下文
        task_context = {}
        
        # 从依赖任务获取上下文
        for dep_task in self.context:
            if dep_task.output:
                task_context[dep_task.description[:30]] = dep_task.output
        
        # 合并额外上下文
        if context_data:
            task_context.update(context_data)
        
        # 执行任务
        try:
            self.output = self.agent.execute_task(self, task_context)
            self.status = TaskStatus.COMPLETED
        except Exception as e:
            self.output = f"执行失败: {str(e)}"
            self.status = TaskStatus.FAILED
        
        return self.output
    
    def is_ready(self) -> bool:
        """检查任务是否就绪（所有依赖已完成）"""
        for dep_task in self.context:
            if dep_task.status != TaskStatus.COMPLETED:
                return False
        return True
    
    def __repr__(self) -> str:
        return f"Task(description='{self.description[:30]}...', status={self.status.value})"


class TaskManager:
    """任务管理器"""
    
    def __init__(self):
        self.tasks: Dict[str, Task] = {}
        self.execution_order: List[str] = []
    
    def add_task(self, task_id: str, task: Task):
        """添加任务"""
        self.tasks[task_id] = task
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """获取任务"""
        return self.tasks.get(task_id)
    
    def get_ready_tasks(self) -> List[Task]:
        """获取就绪任务"""
        return [
            task for task in self.tasks.values()
            if task.status == TaskStatus.PENDING and task.is_ready()
        ]
    
    def execute_ready_tasks(self) -> List[str]:
        """执行所有就绪任务"""
        executed = []
        ready_tasks = self.get_ready_tasks()
        
        for task in ready_tasks:
            task.execute()
            executed.append(task.description[:30])
        
        return executed
    
    def execute_all(self) -> Dict[str, str]:
        """执行所有任务（按依赖顺序）"""
        results = {}
        max_iterations = len(self.tasks) * 2
        iteration = 0
        
        while iteration < max_iterations:
            ready_tasks = self.get_ready_tasks()
            
            if not ready_tasks:
                # 检查是否所有任务都已完成
                all_completed = all(
                    t.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]
                    for t in self.tasks.values()
                )
                if all_completed:
                    break
            
            for task in ready_tasks:
                task.execute()
                results[task.description[:30]] = task.output
            
            iteration += 1
        
        return results
    
    def get_execution_plan(self) -> List[List[str]]:
        """获取执行计划（拓扑排序）"""
        # 简单的拓扑排序
        plan = []
        remaining = set(self.tasks.keys())
        
        while remaining:
            # 找到没有未完成依赖的任务
            batch = []
            for task_id in remaining:
                task = self.tasks[task_id]
                deps = set(task.dependencies)
                if deps.intersection(remaining) == set():
                    batch.append(task_id)
            
            if not batch:
                # 有循环依赖
                break
            
            plan.append(batch)
            remaining -= set(batch)
        
        return plan
    
    def get_status_summary(self) -> Dict[str, int]:
        """获取状态摘要"""
        summary = {}
        for status in TaskStatus:
            count = sum(1 for t in self.tasks.values() if t.status == status)
            summary[status.value] = count
        return summary
