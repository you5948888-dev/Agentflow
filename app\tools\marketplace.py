"""工具市场"""

from typing import List, Dict, Any, Optional
from .registry import ToolRegistry


class ToolMarketplace:
    """工具市场"""
    
    def __init__(self, registry: ToolRegistry):
        self.registry = registry
        self.marketplace_tools = {}
    
    def register_tool(self, tool_id: str, tool_info: Dict[str, Any]) -> None:
        """注册工具到市场"""
        self.marketplace_tools[tool_id] = tool_info
    
    def get_tool(self, tool_id: str) -> Optional[Dict[str, Any]]:
        """获取工具信息"""
        return self.marketplace_tools.get(tool_id)
    
    def list_tools(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出所有工具"""
        if category:
            return [t for t in self.marketplace_tools.values() if t.get("category") == category]
        return list(self.marketplace_tools.values())
    
    def search_tools(self, query: str) -> List[Dict[str, Any]]:
        """搜索工具"""
        results = []
        for tool in self.marketplace_tools.values():
            if query.lower() in tool.get("name", "").lower() or \
               query.lower() in tool.get("description", "").lower():
                results.append(tool)
        return results
    
    def install_tool(self, tool_id: str) -> bool:
        """安装工具"""
        if tool_id in self.marketplace_tools:
            tool_info = self.marketplace_tools[tool_id]
            # 注册到本地注册表
            self.registry.register_tool(tool_id, tool_info)
            return True
        return False
    
    def uninstall_tool(self, tool_id: str) -> bool:
        """卸载工具"""
        if tool_id in self.marketplace_tools:
            # 从本地注册表移除
            self.registry.unregister_tool(tool_id)
            return True
        return False
