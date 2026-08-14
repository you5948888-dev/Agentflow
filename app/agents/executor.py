"""执行Agent"""

from typing import List, Dict, Any, Optional
from .base_agent import BaseAgent


class ExecutorAgent(BaseAgent):
    """执行Agent"""
    
    def __init__(self, agent_id: str, name: str, **kwargs):
        super().__init__(agent_id, name, **kwargs)
        self.tasks = {}
    
    def execute_task(self, task_id: str, task_info: Dict[str, Any]) -> Dict[str, Any]:
        """执行任务"""
        self.tasks[task_id] = {
            "task_info": task_info,
            "status": "executing",
            "started_at": None,
            "completed_at": None,
            "result": None,
        }
        
        try:
            # 执行任务
            result = self._execute_task_logic(task_info)
            
            self.tasks[task_id]["status"] = "completed"
            self.tasks[task_id]["result"] = result
            
            return {
                "task_id": task_id,
                "status": "completed",
                "result": result,
            }
        except Exception as e:
            self.tasks[task_id]["status"] = "failed"
            self.tasks[task_id]["error"] = str(e)
            
            return {
                "task_id": task_id,
                "status": "failed",
                "error": str(e),
            }
    
    def _execute_task_logic(self, task_info: Dict[str, Any]) -> Any:
        """执行任务逻辑"""
        task_type = task_info.get("type", "unknown")
        
        if task_type == "search":
            return self._execute_search_task(task_info)
        elif task_type == "calculation":
            return self._execute_calculation_task(task_info)
        elif task_type == "code_execution":
            return self._execute_code_task(task_info)
        else:
            return {"message": f"未知任务类型: {task_type}"}
    
    def _execute_search_task(self, task_info: Dict[str, Any]) -> Dict[str, Any]:
        """执行搜索任务"""
        query = task_info.get("query", "")
        return {"type": "search", "query": query, "results": []}
    
    def _execute_calculation_task(self, task_info: Dict[str, Any]) -> Dict[str, Any]:
        """执行计算任务"""
        expression = task_info.get("expression", "")
        return {"type": "calculation", "expression": expression, "result": 0}
    
    def _execute_code_task(self, task_info: Dict[str, Any]) -> Dict[str, Any]:
        """执行代码任务"""
        code = task_info.get("code", "")
        return {"type": "code_execution", "code": code, "output": ""}
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务状态"""
        return self.tasks.get(task_id)
    
    def list_tasks(self) -> List[Dict[str, Any]]:
        """列出所有任务"""
        return [
            {"task_id": k, **v}
            for k, v in self.tasks.items()
        ]
    
    def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        if task_id in self.tasks:
            self.tasks[task_id]["status"] = "cancelled"
            return True
        return False
