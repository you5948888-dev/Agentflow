"""可插拔Skill系统 (借鉴CrewAI + AutoGen)"""

from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import inspect


@dataclass
class SkillParameter:
    """Skill参数定义"""
    name: str
    type: str
    description: str
    required: bool = True
    default: Any = None


class BaseSkill(ABC):
    """Skill基类"""
    
    name: str = ""
    description: str = ""
    version: str = "1.0.0"
    parameters: List[SkillParameter] = []
    
    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """执行Skill"""
        pass
    
    def get_schema(self) -> Dict[str, Any]:
        """获取Schema (用于Function Calling)"""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": {
                    p.name: {"type": p.type, "description": p.description}
                    for p in self.parameters
                },
                "required": [p.name for p in self.parameters if p.required],
            },
        }
    
    def validate_parameters(self, **kwargs) -> Dict[str, Any]:
        """验证参数"""
        validated = {}
        for param in self.parameters:
            if param.name in kwargs:
                validated[param.name] = kwargs[param.name]
            elif param.required:
                raise ValueError(f"缺少必需参数: {param.name}")
            else:
                validated[param.name] = param.default
        return validated


class SkillRegistry:
    """Skill注册表"""
    
    def __init__(self):
        self.skills: Dict[str, BaseSkill] = {}
        self.categories: Dict[str, List[str]] = {}
    
    def register(self, skill: BaseSkill, category: str = "general"):
        """注册Skill"""
        self.skills[skill.name] = skill
        if category not in self.categories:
            self.categories[category] = []
        if skill.name not in self.categories[category]:
            self.categories[category].append(skill.name)
    
    def unregister(self, name: str):
        """注销Skill"""
        if name in self.skills:
            del self.skills[name]
            for category, skills in self.categories.items():
                if name in skills:
                    skills.remove(name)
    
    def get(self, name: str) -> Optional[BaseSkill]:
        """获取Skill"""
        return self.skills.get(name)
    
    def list_skills(self, category: str = None) -> List[str]:
        """列出Skill"""
        if category:
            return self.categories.get(category, [])
        return list(self.skills.keys())
    
    def list_categories(self) -> List[str]:
        """列出分类"""
        return list(self.categories.keys())
    
    def get_schemas(self, category: str = None) -> List[Dict[str, Any]]:
        """获取Schema列表"""
        skills = self.list_skills(category)
        return [self.skills[name].get_schema() for name in skills if name in self.skills]
    
    def execute(self, name: str, **kwargs) -> Any:
        """执行Skill"""
        skill = self.get(name)
        if not skill:
            from ..exceptions import SkillNotFoundError
            raise SkillNotFoundError(name)
        
        validated_params = skill.validate_parameters(**kwargs)
        return skill.execute(**validated_params)


# ============================================================
# 内置Skill
# ============================================================

class SearchSkill(BaseSkill):
    """搜索Skill"""
    name = "search"
    description = "搜索互联网获取信息"
    parameters = [
        SkillParameter(name="query", type="string", description="搜索查询", required=True),
        SkillParameter(name="max_results", type="integer", description="最大结果数", required=False, default=5),
    ]
    
    def execute(self, query: str, max_results: int = 5, **kwargs) -> Dict[str, Any]:
        return {"query": query, "results": []}


class ScraperSkill(BaseSkill):
    """爬虫Skill"""
    name = "scraper"
    description = "抓取网页内容"
    parameters = [
        SkillParameter(name="url", type="string", description="网页URL", required=True),
    ]
    
    def execute(self, url: str, **kwargs) -> Dict[str, Any]:
        return {"url": url, "content": ""}


class CalculatorSkill(BaseSkill):
    """计算器Skill"""
    name = "calculator"
    description = "执行数学计算"
    parameters = [
        SkillParameter(name="expression", type="string", description="数学表达式", required=True),
    ]
    
    def execute(self, expression: str, **kwargs) -> Dict[str, Any]:
        try:
            result = eval(expression)
            return {"expression": expression, "result": result}
        except Exception as e:
            return {"expression": expression, "error": str(e)}


class CodeExecutionSkill(BaseSkill):
    """代码执行Skill"""
    name = "code_execution"
    description = "执行Python代码"
    parameters = [
        SkillParameter(name="code", type="string", description="Python代码", required=True),
    ]
    
    def execute(self, code: str, **kwargs) -> Dict[str, Any]:
        return {"code": code, "output": "执行结果..."}


# ============================================================
# 全局注册表
# ============================================================

_skill_registry = None


def get_skill_registry() -> SkillRegistry:
    """获取全局Skill注册表"""
    global _skill_registry
    if _skill_registry is None:
        _skill_registry = SkillRegistry()
        
        # 注册内置Skill
        _skill_registry.register(SearchSkill(), category="search")
        _skill_registry.register(ScraperSkill(), category="search")
        _skill_registry.register(CalculatorSkill(), category="utility")
        _skill_registry.register(CodeExecutionSkill(), category="code")
    
    return _skill_registry
