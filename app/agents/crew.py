"""Crew系统 (借鉴CrewAI)"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import time


class CrewProcess(Enum):
    """Crew执行流程"""
    SEQUENTIAL = "sequential"    # 顺序执行
    HIERARCHICAL = "hierarchical"  # 层级执行
    PARALLEL = "parallel"        # 并行执行


@dataclass
class CrewConfig:
    """Crew配置"""
    agents: List[Any] = field(default_factory=list)      # Agent列表
    tasks: List[Any] = field(default_factory=list)        # 任务列表
    process: CrewProcess = CrewProcess.SEQUENTIAL         # 执行流程
    verbose: bool = True                                  # 详细输出
    memory: bool = True                                   # 启用记忆
    cache: bool = True                                    # 启用缓存
    max_rpm: int = 100                                    # 最大请求/分钟
    language: str = "zh"                                  # 语言
    full_output: bool = False                             # 完整输出


class Crew:
    """Crew - 多Agent协作团队 (借鉴CrewAI)
    
    特点：
    1. 多Agent协作
    2. 任务编排
    3. 流程控制
    4. 结果聚合
    """
    
    def __init__(
        self,
        agents: List[Any] = None,
        tasks: List[Any] = None,
        process: CrewProcess = CrewProcess.SEQUENTIAL,
        verbose: bool = True,
        memory: bool = True,
        cache: bool = True,
        max_rpm: int = 100,
        language: str = "zh",
        full_output: bool = False,
        **kwargs,
    ):
        self.agents = agents or []
        self.tasks = tasks or []
        self.process = process
        self.verbose = verbose
        self.memory = memory
        self.cache = cache
        self.max_rpm = max_rpm
        self.language = language
        self.full_output = full_output
        
        # 执行历史
        self.execution_history = []
        
        # 验证配置
        self._validate()
    
    def _validate(self):
        """验证配置"""
        if not self.agents:
            raise ValueError("至少需要一个Agent")
        
        if not self.tasks:
            raise ValueError("至少需要一个任务")
        
        # 检查任务是否都有Agent
        for task in self.tasks:
            if not task.agent:
                # 自动分配Agent
                if self.agents:
                    task.agent = self.agents[0]
    
    def kickoff(self, inputs: Dict[str, Any] = None) -> str:
        """开始执行"""
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"=> Crew 开始执行")
            print(f"{'='*60}")
            print(f"Agent数量: {len(self.agents)}")
            print(f"任务数量: {len(self.tasks)}")
            print(f"执行流程: {self.process.value}")
            print(f"{'='*60}\n")
        
        start_time = time.time()
        
        # 根据流程执行
        if self.process == CrewProcess.SEQUENTIAL:
            result = self._execute_sequential(inputs)
        elif self.process == CrewProcess.HIERARCHICAL:
            result = self._execute_hierarchical(inputs)
        elif self.process == CrewProcess.PARALLEL:
            result = self._execute_parallel(inputs)
        else:
            result = self._execute_sequential(inputs)
        
        end_time = time.time()
        
        if self.verbose:
            print(f"\n{'='*60}")
            print(f"[OK] Crew 执行完成")
            print(f"耗时: {end_time - start_time:.2f}秒")
            print(f"{'='*60}\n")
        
        # 保存执行历史
        self.execution_history.append({
            "timestamp": time.time(),
            "process": self.process.value,
            "tasks_count": len(self.tasks),
            "duration": end_time - start_time,
            "result": result[:200] if result else "",
        })
        
        return result
    
    def _execute_sequential(self, inputs: Dict[str, Any] = None) -> str:
        """顺序执行"""
        results = []
        
        for i, task in enumerate(self.tasks):
            if self.verbose:
                print(f">> 任务 {i+1}/{len(self.tasks)}: {task.description[:50]}...")
                print(f"   Agent: {task.agent.role}")
            
            # 执行任务
            task.execute(inputs)
            
            if self.verbose:
                print(f"   状态: {task.status.value}")
                if task.output:
                    print(f"   输出: {task.output[:100]}...")
            
            results.append(task.output)
        
        # 返回最后一个任务的结果
        return results[-1] if results else ""
    
    def _execute_hierarchical(self, inputs: Dict[str, Any] = None) -> str:
        """层级执行（Manager模式）"""
        # 找到或创建Manager
        manager = self._get_or_create_manager()
        
        if self.verbose:
            print(f"👔 Manager: {manager.role}")
            print(f"   分配任务给团队成员...\n")
        
        # Manager分配任务
        results = []
        for task in self.tasks:
            # 找到最适合的Agent
            best_agent = self._find_best_agent(task)
            
            if best_agent and best_agent != task.agent:
                if self.verbose:
                    print(f"   委派: {task.description[:30]}... -> {best_agent.role}")
                task.agent = best_agent
            
            task.execute(inputs)
            results.append(task.output)
        
        return results[-1] if results else ""
    
    def _execute_parallel(self, inputs: Dict[str, Any] = None) -> str:
        """并行执行"""
        import concurrent.futures
        
        results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(self.tasks)) as executor:
            # 提交所有任务
            futures = {
                executor.submit(task.execute, inputs): task
                for task in self.tasks
            }
            
            # 收集结果
            for future in concurrent.futures.as_completed(futures):
                task = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                    
                    if self.verbose:
                        print(f"[OK] 完成: {task.description[:30]}...")
                except Exception as e:
                    if self.verbose:
                        print(f"[FAIL] 失败: {task.description[:30]}... - {e}")
        
        return results[-1] if results else ""
    
    def _get_or_create_manager(self):
        """获取或创建Manager"""
        # 查找Manager角色的Agent
        for agent in self.agents:
            if hasattr(agent, 'role') and 'manager' in agent.role.lower():
                return agent
        
        # 创建默认Manager
        from .crew_agent import Agent
        return Agent(
            role="Manager",
            goal="协调团队完成任务",
            backstory="你是一位经验丰富的项目经理，擅长任务分配和团队协调。",
        )
    
    def _find_best_agent(self, task):
        """找到最适合任务的Agent"""
        # 简单匹配：根据任务描述和Agent角色
        task_desc = task.description.lower()
        
        for agent in self.agents:
            if hasattr(agent, 'role'):
                role = agent.role.lower()
                if role in task_desc or task_desc in role:
                    return agent
        
        return task.agent
    
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        return {
            "agents": len(self.agents),
            "tasks": len(self.tasks),
            "process": self.process.value,
            "completed": sum(1 for t in self.tasks if t.status.value == "completed"),
            "failed": sum(1 for t in self.tasks if t.status.value == "failed"),
            "pending": sum(1 for t in self.tasks if t.status.value == "pending"),
        }
    
    def __repr__(self) -> str:
        return f"Crew(agents={len(self.agents)}, tasks={len(self.tasks)}, process={self.process.value})"


# 便捷函数
def create_crew(
    agents: List[Any],
    tasks: List[Any],
    process: str = "sequential",
    **kwargs,
) -> Crew:
    """创建Crew"""
    process_map = {
        "sequential": CrewProcess.SEQUENTIAL,
        "hierarchical": CrewProcess.HIERARCHICAL,
        "parallel": CrewProcess.PARALLEL,
    }
    
    return Crew(
        agents=agents,
        tasks=tasks,
        process=process_map.get(process, CrewProcess.SEQUENTIAL),
        **kwargs,
    )
