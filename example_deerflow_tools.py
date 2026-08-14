"""DeerFlow风格工具使用示例"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.tools.builtin import (
    DuckDuckGoSearchTool,
    WebScraperTool,
    ContentExtractorTool,
)


async def example_duckduckgo_search():
    """DuckDuckGo搜索示例"""
    print("=== DuckDuckGo 搜索示例 ===\n")
    
    search = DuckDuckGoSearchTool()
    
    # 搜索
    result = await search.execute(
        query="AI Agent 工作流",
        max_results=3,
    )
    
    print(f"搜索查询: {result.get('query')}")
    print(f"结果数量: {result.get('total')}")
    
    for i, item in enumerate(result.get('results', []), 1):
        print(f"\n{i}. {item.get('title')}")
        print(f"   URL: {item.get('url')}")
        print(f"   内容: {item.get('content', '')[:100]}...")


async def example_web_scraper():
    """网页爬虫示例"""
    print("\n=== 网页爬虫示例 ===\n")
    
    scraper = WebScraperTool()
    
    # 抓取网页
    result = await scraper.execute(
        url="https://example.com",
        extract_text=True,
        extract_links=True,
        max_length=500,
    )
    
    print(f"URL: {result.get('url')}")
    print(f"状态码: {result.get('status_code')}")
    print(f"文本长度: {result.get('text_length')}")
    print(f"链接数量: {result.get('links_count')}")
    
    if 'text' in result:
        print(f"\n文本内容（前200字）:")
        print(result['text'][:200] + "...")


async def example_content_extractor():
    """内容提取示例"""
    print("\n=== 内容提取示例 ===\n")
    
    extractor = ContentExtractorTool()
    
    # 提取内容
    result = await extractor.execute(
        url="https://example.com",
    )
    
    print(f"URL: {result.get('url')}")
    print(f"标题: {result.get('title')}")
    print(f"描述: {result.get('description')}")
    print(f"文本长度: {result.get('text_length')}")
    print(f"图片数量: {result.get('images_count')}")
    
    if 'text' in result:
        print(f"\n正文（前300字）:")
        print(result['text'][:300] + "...")


async def main():
    """主函数"""
    print("DeerFlow 风格工具示例")
    print("=" * 50)
    
    await example_duckduckgo_search()
    await example_web_scraper()
    await example_content_extractor()
    
    print("\n" + "=" * 50)
    print("示例完成！")


if __name__ == "__main__":
    asyncio.run(main())
