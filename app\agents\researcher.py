"""研究员Agent (参考DeerFlow)"""

from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent


class ResearcherAgent(BaseAgent):
    """研究员Agent - 负责信息收集和分析 (参考DeerFlow)"""
    
    def __init__(self, agent_id: str, name: str, llm=None, tools=None, **kwargs):
        super().__init__(agent_id, name, **kwargs)
        self.llm = llm
        self.tools = tools or {}
        self.research_history = []
    
    async def research(self, query: str, depth: int = 3, **kwargs) -> Dict[str, Any]:
        """执行研究任务
        
        Args:
            query: 研究查询
            depth: 研究深度（迭代次数）
        
        Returns:
            研究结果
        """
        results = []
        current_query = query
        
        for i in range(depth):
            # 搜索信息
            search_results = await self._search(current_query)
            
            # 分析结果
            analysis = await self._analyze(search_results)
            
            results.append({
                "iteration": i,
                "query": current_query,
                "search_results": search_results,
                "analysis": analysis,
            })
            
            # 生成后续查询（如果需要更深入研究）
            if i < depth - 1:
                current_query = await self._generate_followup(analysis)
        
        # 总结研究结果
        summary = await self._summarize(results)
        
        # 保存研究历史
        self.research_history.append({
            "query": query,
            "depth": depth,
            "results": results,
            "summary": summary,
        })
        
        return {
            "query": query,
            "depth": depth,
            "iterations": results,
            "summary": summary,
        }
    
    async def _search(self, query: str) -> List[Dict[str, Any]]:
        """搜索信息"""
        search_tool = self.tools.get("search")
        if search_tool:
            return await search_tool.execute(query=query, num_results=5)
        
        # 默认搜索实现
        return [
            {"title": f"搜索结果: {query}", "content": "搜索工具未配置"},
        ]
    
    async def _analyze(self, search_results: List[Dict[str, Any]]) -> str:
        """分析搜索结果"""
        if not self.llm:
            return "LLM未配置，无法分析"
        
        # 构建提示
        results_text = "\n".join([
            f"- {r.get('title', '')}: {r.get('content', '')[:100]}"
            for r in search_results
        ])
        
        prompt = f"""分析以下搜索结果，提取关键信息：

{search_results_text}

请提供：
1. 主要发现
2. 关键观点
3. 进一步研究方向
"""
        
        # 调用LLM
        try:
            response = await self.llm.generate(prompt)
            return response
        except Exception as e:
            return f"分析失败: {str(e)}"
    
    async def _generate_followup(self, analysis: str) -> str:
        """生成后续查询"""
        if not self.llm:
            return "后续研究"
        
        prompt = f"""基于以下分析，生成进一步研究的查询：

{analysis}

请生成一个具体的、可搜索的查询。
"""
        
        try:
            response = await self.llm.generate(prompt)
            return response
        except Exception:
            return "进一步研究"
    
    async def _summarize(self, results: List[Dict[str, Any]]) -> str:
        """总结研究结果"""
        if not self.llm:
            return "LLM未配置，无法总结"
        
        # 构建总结提示
        all_analyses = "\n\n".join([
            f"## 迭代 {r['iteration']}\n{r['analysis']}"
            for r in results
        ])
        
        prompt = f"""总结以下研究结果：

{all_analyses}

请提供：
1. 核心发现
2. 主要结论
3. 建议
"""
        
        try:
            response = await self.llm.generate(prompt)
            return response
        except Exception as e:
            return f"总结失败: {str(e)}"
    
    def get_research_history(self) -> List[Dict[str, Any]]:
        """获取研究历史"""
        return self.research_history
    
    def clear_history(self):
        """清除研究历史"""
        self.research_history = []
