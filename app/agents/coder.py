"""编码员Agent (参考DeerFlow)"""

from typing import Dict, Any, Optional
from .base_agent import BaseAgent


class CoderAgent(BaseAgent):
    """编码员Agent - 负责代码生成和执行 (参考DeerFlow)"""
    
    def __init__(self, agent_id: str, name: str, llm=None, code_executor=None, **kwargs):
        super().__init__(agent_id, name, **kwargs)
        self.llm = llm
        self.code_executor = code_executor
        self.code_history = []
    
    async def generate_code(self, requirements: str, language: str = "python", **kwargs) -> Dict[str, Any]:
        """生成代码
        
        Args:
            requirements: 代码需求
            language: 编程语言
        
        Returns:
            代码生成结果
        """
        # 生成代码
        code = await self._generate(requirements, language)
        
        # 验证代码
        validation = await self._validate(code, language)
        
        # 执行代码（如果需要）
        execution_result = None
        if validation["valid"] and self.code_executor:
            execution_result = await self._execute(code, language)
        
        # 保存代码历史
        self.code_history.append({
            "requirements": requirements,
            "language": language,
            "code": code,
            "validation": validation,
            "execution_result": execution_result,
        })
        
        return {
            "requirements": requirements,
            "language": language,
            "code": code,
            "validation": validation,
            "execution_result": execution_result,
        }
    
    async def _generate(self, requirements: str, language: str) -> str:
        """生成代码"""
        if not self.llm:
            return f"# LLM未配置\n# 需求: {requirements}"
        
        prompt = f"""根据以下需求生成{language}代码：

需求：{requirements}

要求：
1. 代码完整可运行
2. 包含必要的注释
3. 遵循最佳实践
4. 处理异常情况

请只返回代码，不要包含其他说明。
"""
        
        try:
            response = await self.llm.generate(prompt)
            return response
        except Exception as e:
            return f"# 生成失败: {str(e)}"
    
    async def _validate(self, code: str, language: str) -> Dict[str, Any]:
        """验证代码"""
        if language == "python":
            return await self._validate_python(code)
        else:
            return {"valid": True, "error": None, "warnings": []}
    
    async def _validate_python(self, code: str) -> Dict[str, Any]:
        """验证Python代码"""
        # 语法检查
        try:
            compile(code, '<string>', 'exec')
        except SyntaxError as e:
            return {
                "valid": False,
                "error": f"语法错误: {str(e)}",
                "warnings": [],
            }
        
        # 安全检查
        warnings = []
        dangerous_patterns = [
            "import os",
            "import sys",
            "subprocess",
            "eval(",
            "exec(",
        ]
        
        for pattern in dangerous_patterns:
            if pattern in code:
                warnings.append(f"警告: 代码包含潜在危险操作 '{pattern}'")
        
        return {
            "valid": True,
            "error": None,
            "warnings": warnings,
        }
    
    async def _execute(self, code: str, language: str) -> Dict[str, Any]:
        """执行代码"""
        if not self.code_executor:
            return {"success": False, "output": "代码执行器未配置"}
        
        try:
            result = await self.code_executor.execute(code, language)
            return {
                "success": True,
                "output": result.get("output", ""),
                "error": result.get("error"),
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
            }
    
    async def improve_code(self, code: str, feedback: str, **kwargs) -> Dict[str, Any]:
        """改进代码
        
        Args:
            code: 原始代码
            feedback: 反馈意见
        
        Returns:
            改进后的代码
        """
        if not self.llm:
            return {"code": code, "improved": False}
        
        prompt = f"""根据反馈改进以下代码：

原始代码：
```python
{code}
```

反馈：{feedback}

请返回改进后的代码。
"""
        
        try:
            improved_code = await self.llm.generate(prompt)
            validation = await self._validate(improved_code, "python")
            
            return {
                "code": improved_code,
                "validation": validation,
                "improved": True,
            }
        except Exception as e:
            return {
                "code": code,
                "error": str(e),
                "improved": False,
            }
    
    def get_code_history(self) -> list:
        """获取代码历史"""
        return self.code_history
    
    def clear_history(self):
        """清除代码历史"""
        self.code_history = []
