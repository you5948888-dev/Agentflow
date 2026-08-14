"""研究员Agent增强版 (参考DeerFlow)"""

from typing import Dict, Any, List, Optional
from .base_agent import BaseAgent


class ResearcherAgentV2(BaseAgent):
    """研究员Agent增强版 - 集成搜索和爬虫功能 (参考DeerFlow)"""
    
    def __init__(self, agent_id: str, name: str, llm=None, **kwargs):
        super().__init__(agent_id, name, **kwargs)
        self.llm = llm
        
        # 初始化工具
        from ..tools.builtin import (
            DuckDuckGoSearchTool,
            WebScraperTool,
            ContentExtractorTool,
        )
        
        self.search_tool = DuckDuckGoSearchTool()
        self.scraper = WebScraperTool()
        self.extractor = ContentExtractorTool()
        
        self.research_history = []
    
    async def research(self, query: str, depth: int = 2, 
                      max_results: int = 5, **kwargs) -> Dict[str, Any]:
        """执行研究任务
        
        Args:
            query: 研究查询
            depth: 研究深度
            max_results: 每次搜索最大结果数
        
        Returns:
            研究结果
        """
        all_results = []
        visited_urls = set()
        
        # 第一轮：搜索
        print(f"[研究员] 搜索: {query}")
        search_result = await self.search_tool.execute(
            query=query,
            max_results=max_results,
        )
        
        search_items = search_result.get('results', [])
        all_results.extend(search_items)
        
        # 第二轮：抓取前几个网页
        for item in search_items[:3]:
            url = item.get('url', '')
            if url and url not in visited_urls:
                print(f"[研究员] 抓取: {url}")
                visited_urls.add(url)
                
                content = await self.extractor.execute(url=url)
                if 'error' not in content:
                    item['content'] = content.get('text', '')[:2000]
                    item['title_extracted'] = content.get('title', '')
        
        # 生成摘要
        summary = await self._generate_summary(query, all_results)
        
        # 保存历史
        self.research_history.append({
            'query': query,
            'depth': depth,
            'results_count': len(all_results),
            'summary': summary,
        })
        
        return {
            'query': query,
            'results': all_results,
            'results_count': len(all_results),
            'summary': summary,
        }
    
    async def _generate_summary(self, query: str, results: List[Dict]) -> str:
        """生成研究摘要"""
        if not self.llm:
            # 如果没有LLM，生成简单摘要
            titles = [r.get('title', '') for r in results[:5]]
            return f"关于'{query}'的搜索结果：\n" + "\n".join(f"- {t}" for t in titles if t)
        
        # 使用LLM生成摘要
        results_text = "\n".join([
            f"标题: {r.get('title', '')}\n内容: {r.get('content', '')[:200]}"
            for r in results[:5]
        ])
        
        prompt = f"""根据以下搜索结果，为查询"{query}"生成一个简洁的研究摘要：

{results_text}

请提供：
1. 核心发现（2-3点）
2. 关键信息
3. 总结
"""
        
        try:
            summary = await self.llm.generate(prompt)
            return summary
        except Exception as e:
            return f"摘要生成失败: {str(e)}"
    
    async def deep_research(self, query: str, **kwargs) -> Dict[str, Any]:
        """深度研究 - 多轮搜索和分析"""
        print(f"[研究员] 开始深度研究: {query}")
        
        # 第一轮：初始搜索
        initial_result = await self.research(query, depth=1)
        
        # 分析初始结果，生成后续查询
        followup_queries = await self._generate_followup_queries(
            query, initial_result['results']
        )
        
        # 后续搜索
        all_results = list(initial_result['results'])
        
        for followup_query in followup_queries[:2]:
            print(f"[研究员] 后续搜索: {followup_query}")
            followup_result = await self.research(followup_query, depth=1)
            all_results.extend(followup_result['results'])
        
        # 生成最终摘要
        final_summary = await self._generate_summary(query, all_results)
        
        return {
            'query': query,
            'initial_results': initial_result['results_count'],
            'total_results': len(all_results),
            'followup_queries': followup_queries,
            'summary': final_summary,
        }
    
    async def _generate_followup_queries(self, original_query: str, 
                                        results: List[Dict]) -> List[str]:
        """生成后续查询"""
        if not self.llm:
            # 默认后续查询
            return [
                f"{original_query} 最新进展",
                f"{original_query} 实践案例",
            ]
        
        results_text = "\n".join([
            f"- {r.get('title', '')}"
            for r in results[:5]
        ])
        
        prompt = f"""基于原始查询和初始结果，生成2-3个后续搜索查询：

原始查询: {original_query}

初始结果:
{results_text}

请生成2-3个更具体的后续查询，每行一个。
"""
        
        try:
            response = await self.llm.generate(prompt)
            queries = [q.strip() for q in response.split('\n') if q.strip()]
            return queries[:3]
        except Exception:
            return [
                f"{original_query} 详细解释",
                f"{original_query} 实际应用",
            ]
    
    def get_history(self) -> List[Dict]:
        """获取研究历史"""
        return self.research_history
    
    def clear_history(self):
        """清除历史"""
        self.research_history = []
