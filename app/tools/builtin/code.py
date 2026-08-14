"""代码执行工具"""

from typing import List, Dict, Any, Optional
from ..base import BaseTool


class CodeExecutionTool(BaseTool):
    """代码执行工具"""
    
    def __init__(self):
        super().__init__(
            name="code_execution",
            description="代码执行工具，用于执行Python代码",
        )
    
    def execute(self, code: str, language: str = "python", **kwargs) -> Dict[str, Any]:
        """执行代码"""
        if language != "python":
            return {"error": f"不支持的语言: {language}"}
        
        try:
            # 安全执行代码
            result = self._execute_python_code(code)
            return {
                "result": result,
                "code": code,
                "language": language,
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _execute_python_code(self, code: str) -> Any:
        """执行Python代码"""
        # 创建安全的执行环境
        safe_globals = {"__builtins__": {}}
        safe_locals = {}
        
        # 执行代码
        exec(code, safe_globals, safe_locals)
        
        # 返回最后一个表达式的结果
        if "result" in safe_locals:
            return safe_locals["result"]
        return None
    
    def get_schema(self) -> Dict[str, Any]:
        """获取工具参数模式"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "要执行的代码",
                        },
                        "language": {
                            "type": "string",
                            "description": "编程语言",
                            "default": "python",
                        },
                    },
                    "required": ["code"],
                },
            },
        }
