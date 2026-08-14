"""搜索工具 (参考DeerFlow)"""

import os
from typing import Dict, Any, List, Optional
from ..base import BaseTool


class TavilySearchTool(BaseTool):
    """Tavily搜索工具 (参考DeerFlow)
    
    Tavily是AI优化的搜索API，专为AI Agent设计
    官网: https://tavily.com/
    """
    
    name = "tavily_search"
    description = "使用Tavily进行AI优化的网络搜索"
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("TAVILY_API_KEY")
        self._client = None
    
    @property
    def client(self):
        """懒加载Tavily客户端"""
        if self._client is None:
            try:
                from tavily import TavilyClient
                self._client = TavilyClient(api_key=self.api_key)
            except ImportError:
                raise ImportError("请安装tavily-python: pip install tavily-python")
        return self._client
    
    def get_schema(self) -> Dict[str, Any]:
        """获取工具Schema"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "搜索查询",
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "返回结果数量",
                            "default": 5,
                        },
                        "search_depth": {
                            "type": "string",
                            "description": "搜索深度: basic 或 advanced",
                            "default": "basic",
                            "enum": ["basic", "advanced"],
                        },
                        "include_answer": {
                            "type": "boolean",
                            "description": "是否包含AI生成的答案",
                            "default": True,
                        },
                    },
                    "required": ["query"],
                },
            },
        }
    
    async def execute(self, query: str, max_results: int = 5, 
                     search_depth: str = "basic", include_answer: bool = True,
                     **kwargs) -> Dict[str, Any]:
        """执行搜索"""
        if not self.api_key:
            return {
                "error": "TAVILY_API_KEY未配置",
                "results": [],
            }
        
        try:
            response = self.client.search(
                query=query,
                max_results=max_results,
                search_depth=search_depth,
                include_answer=include_answer,
            )
            
            results = []
            for item in response.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", ""),
                    "score": item.get("score", 0),
                })
            
            return {
                "query": query,
                "answer": response.get("answer", ""),
                "results": results,
                "total": len(results),
            }
        except Exception as e:
            return {
                "error": str(e),
                "results": [],
            }


class DuckDuckGoSearchTool(BaseTool):
    """DuckDuckGo搜索工具 (参考DeerFlow)
    
    DuckDuckGo是免费的搜索引擎，无需API密钥
    """
    
    name = "duckduckgo_search"
    description = "使用DuckDuckGo进行免费网络搜索"
    
    def __init__(self):
        self._engine = None
    
    @property
    def engine(self):
        """懒加载搜索引擎"""
        if self._engine is None:
            try:
                from duckduckgo_search import DDGS
                self._engine = DDGS()
            except ImportError:
                raise ImportError("请安装duckduckgo-search: pip install duckduckgo-search")
        return self._engine
    
    def get_schema(self) -> Dict[str, Any]:
        """获取工具Schema"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "搜索查询",
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "返回结果数量",
                            "default": 5,
                        },
                        "region": {
                            "type": "string",
                            "description": "搜索区域",
                            "default": "wt-wt",
                        },
                    },
                    "required": ["query"],
                },
            },
        }
    
    async def execute(self, query: str, max_results: int = 5, 
                     region: str = "wt-wt", **kwargs) -> Dict[str, Any]:
        """执行搜索"""
        try:
            results = []
            for item in self.engine.text(query, max_results=max_results, region=region):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("href", ""),
                    "content": item.get("body", ""),
                })
            
            return {
                "query": query,
                "results": results,
                "total": len(results),
            }
        except Exception as e:
            return {
                "error": str(e),
                "results": [],
            }


class CombinedSearchTool(BaseTool):
    """组合搜索工具 (参考DeerFlow)
    
    同时使用多个搜索引擎，提供更全面的结果
    """
    
    name = "web_search"
    description = "进行网络搜索，获取最新信息"
    
    def __init__(self, tavily_key: str = None):
        self.tavily = TavilySearchTool(api_key=tavily_key)
        self.duckduckgo = DuckDuckGoSearchTool()
    
    def get_schema(self) -> Dict[str, Any]:
        """获取工具Schema"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "搜索查询",
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "返回结果数量",
                            "default": 5,
                        },
                        "engine": {
                            "type": "string",
                            "description": "搜索引擎: tavily, duckduckgo, auto",
                            "default": "auto",
                            "enum": ["tavily", "duckduckgo", "auto"],
                        },
                    },
                    "required": ["query"],
                },
            },
        }
    
    async def execute(self, query: str, max_results: int = 5, 
                     engine: str = "auto", **kwargs) -> Dict[str, Any]:
        """执行搜索"""
        if engine == "tavily":
            return await self.tavily.execute(query, max_results=max_results)
        elif engine == "duckduckgo":
            return await self.duckduckgo.execute(query, max_results=max_results)
        else:
            # 自动选择：优先使用Tavily，失败则使用DuckDuckGo
            if self.tavily.api_key:
                result = await self.tavily.execute(query, max_results=max_results)
                if "error" not in result:
                    return result
            
            return await self.duckduckgo.execute(query, max_results=max_results)
