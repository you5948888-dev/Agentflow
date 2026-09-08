"""模板市场"""

from typing import Any, Dict, List, Optional


class TemplateMarketplace:
    """模板市场"""

    def __init__(self):
        self.templates = {}

    def register_template(self, template_id: str, template_info: Dict[str, Any]) -> None:
        """注册模板"""
        self.templates[template_id] = template_info

    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """获取模板信息"""
        return self.templates.get(template_id)

    def list_templates(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出所有模板"""
        if category:
            return [t for t in self.templates.values() if t.get("category") == category]
        return list(self.templates.values())

    def search_templates(self, query: str) -> List[Dict[str, Any]]:
        """搜索模板"""
        results = []
        for template in self.templates.values():
            if (
                query.lower() in template.get("name", "").lower()
                or query.lower() in template.get("description", "").lower()
            ):
                results.append(template)
        return results

    def apply_template(self, template_id: str, **kwargs) -> Dict[str, Any]:
        """应用模板"""
        template = self.get_template(template_id)
        if template:
            # 实现模板应用逻辑
            return {"status": "applied", "template": template}
        return {"status": "not_found"}
