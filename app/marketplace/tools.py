"""工具市场"""

from typing import List, Dict, Any, Optional


class ToolMarketplace:
    """工具市场"""
    
    def __init__(self):
        self.tools = {}
    
    def register_tool(self, tool_id: str, tool_info: Dict[str, Any]) -> None:
        """注册工具"""
        self.tools[tool_id] = tool_info
    
    def get_tool(self, tool_id: str) -> Optional[Dict[str, Any]]:
        """获取工具信息"""
        return self.tools.get(tool_id)
    
    def list_tools(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出所有工具"""
        if category:
            return [t for t in self.tools.values() if t.get("category") == category]
        return list(self.tools.values())
    
    def search_tools(self, query: str) -> List[Dict[str, Any]]:
        """搜索工具"""
        results = []
        for tool in self.tools.values():
            if query.lower() in tool.get("name", "").lower() or \
               query.lower() in tool.get("description", "").lower():
                results.append(tool)
        return results
    
    def install_tool(self, tool_id: str) -> bool:
        """安装工具"""
        if tool_id in self.tools:
            # 实现安装逻辑
            return True
        return False
