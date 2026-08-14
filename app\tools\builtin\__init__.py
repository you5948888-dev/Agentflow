"""内置工具 (参考DeerFlow)"""

# 导入旧版工具
from .legacy import (
    KnowledgeSearchTool,
    MajorInfoTool,
    CreditCalculatorTool,
    DateTimeTool,
    register_builtin_tools,
)

# 导入新版工具
from .rag import RAGTool
from .code import CodeExecutionTool
from .calculator import CalculatorTool

# 导入DeerFlow风格工具
from .search import TavilySearchTool, DuckDuckGoSearchTool, CombinedSearchTool
from .scraper import WebScraperTool, ContentExtractorTool

__all__ = [
    # 旧版工具
    "KnowledgeSearchTool",
    "MajorInfoTool",
    "CreditCalculatorTool",
    "DateTimeTool",
    "register_builtin_tools",
    
    # 新版工具
    "RAGTool",
    "CodeExecutionTool",
    "CalculatorTool",
    
    # DeerFlow风格工具
    "TavilySearchTool",
    "DuckDuckGoSearchTool",
    "CombinedSearchTool",
    "WebScraperTool",
    "ContentExtractorTool",
]

# 导入增强版爬虫
from .enhanced_scraper import EnhancedScraperTool, PlaywrightScraperTool, SmartScraperTool
