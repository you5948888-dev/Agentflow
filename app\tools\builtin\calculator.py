"""计算器工具"""

from typing import List, Dict, Any, Optional
from ..base import BaseTool


class CalculatorTool(BaseTool):
    """计算器工具"""
    
    def __init__(self):
        super().__init__(
            name="calculator",
            description="计算器工具，用于执行数学计算",
        )
    
    def execute(self, expression: str, **kwargs) -> Dict[str, Any]:
        """执行计算"""
        try:
            # 安全计算表达式
            result = self._safe_eval(expression)
            return {
                "result": result,
                "expression": expression,
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _safe_eval(self, expression: str) -> float:
        """安全计算表达式"""
        # 只允许数字和基本运算符
        allowed_chars = set("0123456789+-*/.() ")
        if not all(c in allowed_chars for c in expression):
            raise ValueError("表达式包含不允许的字符")
        
        # 计算表达式
        return eval(expression)
    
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
                        "expression": {
                            "type": "string",
                            "description": "数学表达式",
                        },
                    },
                    "required": ["expression"],
                },
            },
        }
