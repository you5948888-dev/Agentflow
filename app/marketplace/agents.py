"""Agent市场"""

from typing import List, Dict, Any, Optional


class AgentMarketplace:
    """Agent市场"""
    
    def __init__(self):
        self.agents = {}
    
    def register_agent(self, agent_id: str, agent_info: Dict[str, Any]) -> None:
        """注册Agent"""
        self.agents[agent_id] = agent_info
    
    def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """获取Agent信息"""
        return self.agents.get(agent_id)
    
    def list_agents(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """列出所有Agent"""
        if category:
            return [a for a in self.agents.values() if a.get("category") == category]
        return list(self.agents.values())
    
    def search_agents(self, query: str) -> List[Dict[str, Any]]:
        """搜索Agent"""
        results = []
        for agent in self.agents.values():
            if query.lower() in agent.get("name", "").lower() or \
               query.lower() in agent.get("description", "").lower():
                results.append(agent)
        return results
