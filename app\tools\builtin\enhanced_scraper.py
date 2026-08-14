"""增强版爬虫工具 - 支持反爬对抗"""

import os
import random
import asyncio
from typing import Dict, Any, List, Optional
from ..base import BaseTool


# 常用User-Agent列表
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
]


class EnhancedScraperTool(BaseTool):
    """增强版爬虫工具 - 支持反爬对抗
    
    功能：
    1. 随机User-Agent
    2. 请求延迟
    3. 代理支持
    4. Cookie管理
    5. 重试机制
    """
    
    name = "enhanced_scraper"
    description = "增强版网页爬虫，支持反爬对抗"
    
    def __init__(self, 
                 proxy: str = None,
                 timeout: int = 30,
                 max_retries: int = 3,
                 delay_range: tuple = (1, 3)):
        """
        Args:
            proxy: 代理地址，如 http://127.0.0.1:7890
            timeout: 请求超时时间
            max_retries: 最大重试次数
            delay_range: 请求延迟范围（秒）
        """
        self.proxy = proxy or os.getenv("HTTP_PROXY")
        self.timeout = timeout
        self.max_retries = max_retries
        self.delay_range = delay_range
        self._session = None
    
    def _get_random_ua(self) -> str:
        """获取随机User-Agent"""
        return random.choice(USER_AGENTS)
    
    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "User-Agent": self._get_random_ua(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Cache-Control": "max-age=0",
        }
    
    async def _get_session(self):
        """获取HTTP会话"""
        import httpx
        
        if self._session is None or self._session.is_closed:
            self._session = httpx.AsyncClient(
                timeout=self.timeout,
                follow_redirects=True,
                headers=self._get_headers(),
                proxies=self.proxy,
                verify=False,  # 某些网站证书问题
            )
        return self._session
    
    async def execute(self, url: str, **kwargs) -> Dict[str, Any]:
        """执行爬取"""
        import re
        
        for attempt in range(self.max_retries):
            try:
                # 随机延迟
                delay = random.uniform(*self.delay_range)
                await asyncio.sleep(delay)
                
                # 更新UA
                session = await self._get_session()
                session.headers["User-Agent"] = self._get_random_ua()
                
                # 发起请求
                response = await session.get(url)
                response.raise_for_status()
                
                html = response.text
                
                # 提取内容
                text = self._extract_text(html)
                title = self._extract_title(html)
                
                return {
                    "url": url,
                    "status_code": response.status_code,
                    "title": title,
                    "text": text[:10000],
                    "text_length": len(text),
                    "attempt": attempt + 1,
                }
                
            except Exception as e:
                if attempt == self.max_retries - 1:
                    return {
                        "error": str(e),
                        "url": url,
                        "attempt": attempt + 1,
                    }
                await asyncio.sleep(2)  # 重试前等待
    
    def _extract_text(self, html: str) -> str:
        """提取文本内容"""
        try:
            from bs4 import BeautifulSoup
            
            soup = BeautifulSoup(html, "html.parser")
            
            # 移除无用标签
            for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                tag.decompose()
            
            # 尝试找主要内容
            main = (
                soup.find("article") or
                soup.find("main") or
                soup.find("div", class_=lambda x: x and ("content" in x.lower() or "article" in x.lower()))
            )
            
            if main:
                text = main.get_text(separator="\n", strip=True)
            else:
                text = soup.get_text(separator="\n", strip=True)
            
            # 清理
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            return "\n".join(lines)
            
        except ImportError:
            import re
            text = re.sub(r'<[^>]+>', ' ', html)
            return re.sub(r'\s+', ' ', text).strip()
    
    def _extract_title(self, html: str) -> str:
        """提取标题"""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            return soup.title.string.strip() if soup.title else ""
        except:
            import re
            match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
            return match.group(1).strip() if match else ""
    
    async def close(self):
        """关闭会话"""
        if self._session:
            await self._session.aclose()


class PlaywrightScraperTool(BaseTool):
    """Playwright爬虫 - 支持JavaScript渲染
    
    功能：
    1. JavaScript渲染
    2. 模拟真实浏览器
    3. 截图功能
    4. 等待加载
    """
    
    name = "playwright_scraper"
    description = "支持JavaScript渲染的爬虫，可处理动态页面"
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self._browser = None
    
    async def _get_browser(self):
        """获取浏览器实例"""
        try:
            from playwright.async_api import async_playwright
            
            if self._browser is None:
                self._playwright = await async_playwright().start()
                self._browser = await self._playwright.chromium.launch(
                    headless=self.headless
                )
            return self._browser
        except ImportError:
            raise ImportError("请安装playwright: pip install playwright && playwright install")
    
    async def execute(self, url: str, wait_for: str = None, 
                     screenshot: bool = False, **kwargs) -> Dict[str, Any]:
        """执行爬取"""
        try:
            browser = await self._get_browser()
            page = await browser.new_page()
            
            # 设置UA
            await page.set_extra_http_headers({
                "User-Agent": random.choice(USER_AGENTS),
            })
            
            # 访问页面
            response = await page.goto(url, wait_until="networkidle")
            
            # 等待特定元素
            if wait_for:
                await page.wait_for_selector(wait_for, timeout=10000)
            
            # 获取内容
            title = await page.title()
            content = await page.content()
            text = await page.inner_text("body")
            
            # 截图
            screenshot_data = None
            if screenshot:
                screenshot_data = await page.screenshot(type="jpeg", quality=80)
            
            await page.close()
            
            result = {
                "url": url,
                "status_code": response.status if response else 200,
                "title": title,
                "text": text[:10000],
                "text_length": len(text),
            }
            
            if screenshot_data:
                import base64
                result["screenshot"] = base64.b64encode(screenshot_data).decode()
            
            return result
            
        except Exception as e:
            return {
                "error": str(e),
                "url": url,
            }
    
    async def close(self):
        """关闭浏览器"""
        if self._browser:
            await self._browser.close()
            await self._playwright.stop()


class SmartScraperTool(BaseTool):
    """智能爬虫 - 自动选择最佳策略
    
    功能：
    1. 自动检测页面类型
    2. 选择最佳爬取策略
    3. 失败自动切换
    """
    
    name = "smart_scraper"
    description = "智能爬虫，自动选择最佳爬取策略"
    
    def __init__(self):
        self.enhanced = EnhancedScraperTool()
        self.playwright = None  # 懒加载
    
    async def execute(self, url: str, force_js: bool = False, **kwargs) -> Dict[str, Any]:
        """智能爬取"""
        
        # 判断是否需要JS渲染
        need_js = force_js or self._need_js_render(url)
        
        if not need_js:
            # 先尝试普通爬取
            result = await self.enhanced.execute(url)
            
            # 检查结果是否有效
            if "error" not in result and len(result.get("text", "")) > 100:
                return result
        
        # 使用Playwright
        try:
            if self.playwright is None:
                self.playwright = PlaywrightScraperTool()
            
            result = await self.playwright.execute(url)
            return result
            
        except Exception as e:
            # Playwright失败，回退到普通爬取
            if "error" not in result:
                return result
            
            return {
                "error": f"所有爬取方式都失败: {str(e)}",
                "url": url,
            }
    
    def _need_js_render(self, url: str) -> bool:
        """判断是否需要JS渲染"""
        # 常见需要JS渲染的网站
        js_sites = [
            "twitter.com", "x.com",
            "instagram.com",
            "linkedin.com",
            "medium.com",
            "vue", "react", "angular",
        ]
        
        url_lower = url.lower()
        return any(site in url_lower for site in js_sites)
    
    async def close(self):
        """关闭资源"""
        await self.enhanced.close()
        if self.playwright:
            await self.playwright.close()
