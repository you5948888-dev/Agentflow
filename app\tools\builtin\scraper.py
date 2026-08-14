"""网页爬虫工具 (参考DeerFlow)"""

import os
import re
from typing import Dict, Any, List, Optional
from ..base import BaseTool


class WebScraperTool(BaseTool):
    """网页爬虫工具 (参考DeerFlow)
    
    用于抓取网页内容并提取有用信息
    """
    
    name = "web_scraper"
    description = "抓取网页内容，提取文本和链接"
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self._session = None
    
    @property
    def session(self):
        """懒加载HTTP会话"""
        if self._session is None:
            import httpx
            self._session = httpx.AsyncClient(
                timeout=self.timeout,
                follow_redirects=True,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                }
            )
        return self._session
    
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
                        "url": {
                            "type": "string",
                            "description": "要抓取的网页URL",
                        },
                        "extract_text": {
                            "type": "boolean",
                            "description": "是否提取纯文本",
                            "default": True,
                        },
                        "extract_links": {
                            "type": "boolean",
                            "description": "是否提取链接",
                            "default": False,
                        },
                        "max_length": {
                            "type": "integer",
                            "description": "最大文本长度",
                            "default": 10000,
                        },
                    },
                    "required": ["url"],
                },
            },
        }
    
    async def execute(self, url: str, extract_text: bool = True, 
                     extract_links: bool = False, max_length: int = 10000,
                     **kwargs) -> Dict[str, Any]:
        """执行网页抓取"""
        try:
            response = await self.session.get(url)
            response.raise_for_status()
            
            html = response.text
            
            result = {
                "url": url,
                "status_code": response.status_code,
                "content_type": response.headers.get("content-type", ""),
            }
            
            if extract_text:
                text = self._extract_text(html)
                if len(text) > max_length:
                    text = text[:max_length] + "..."
                result["text"] = text
                result["text_length"] = len(text)
            
            if extract_links:
                links = self._extract_links(html, url)
                result["links"] = links
                result["links_count"] = len(links)
            
            return result
        except Exception as e:
            return {
                "error": str(e),
                "url": url,
            }
    
    def _extract_text(self, html: str) -> str:
        """从HTML中提取纯文本"""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            
            # 移除脚本和样式
            for script in soup(["script", "style"]):
                script.decompose()
            
            # 获取文本
            text = soup.get_text()
            
            # 清理文本
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
        except ImportError:
            # 如果没有BeautifulSoup，使用简单的正则
            text = re.sub(r'<[^>]+>', ' ', html)
            text = re.sub(r'\s+', ' ', text)
            return text.strip()
    
    def _extract_links(self, html: str, base_url: str) -> List[Dict[str, str]]:
        """从HTML中提取链接"""
        try:
            from bs4 import BeautifulSoup
            from urllib.parse import urljoin
            
            soup = BeautifulSoup(html, "html.parser")
            links = []
            
            for a in soup.find_all('a', href=True):
                href = a['href']
                full_url = urljoin(base_url, href)
                text = a.get_text(strip=True)
                
                if full_url.startswith('http'):
                    links.append({
                        "url": full_url,
                        "text": text,
                    })
            
            return links
        except ImportError:
            return []


class ContentExtractorTool(BaseTool):
    """内容提取工具 (参考DeerFlow)
    
    从网页中提取结构化内容
    """
    
    name = "content_extractor"
    description = "从网页中提取结构化内容（标题、正文、图片等）"
    
    def __init__(self):
        self.scraper = WebScraperTool()
    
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
                        "url": {
                            "type": "string",
                            "description": "要提取内容的网页URL",
                        },
                    },
                    "required": ["url"],
                },
            },
        }
    
    async def execute(self, url: str, **kwargs) -> Dict[str, Any]:
        """提取网页内容"""
        try:
            import httpx
            from bs4 import BeautifulSoup
            from urllib.parse import urljoin
            
            async with httpx.AsyncClient(timeout=30) as client:
                response = await client.get(url, follow_redirects=True)
                response.raise_for_status()
            
            html = response.text
            soup = BeautifulSoup(html, "html.parser")
            
            # 提取标题
            title = ""
            if soup.title:
                title = soup.title.string or ""
            
            # 提取元描述
            description = ""
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc:
                description = meta_desc.get("content", "")
            
            # 提取正文
            # 移除脚本和样式
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            
            # 尝试找到主要内容区域
            main_content = (
                soup.find("article") or 
                soup.find("main") or 
                soup.find("div", class_=re.compile(r"content|article|post", re.I))
            )
            
            if main_content:
                text = main_content.get_text(separator="\n", strip=True)
            else:
                text = soup.get_text(separator="\n", strip=True)
            
            # 提取图片
            images = []
            for img in soup.find_all("img", src=True):
                img_url = urljoin(url, img["src"])
                alt = img.get("alt", "")
                images.append({"url": img_url, "alt": alt})
            
            return {
                "url": url,
                "title": title.strip(),
                "description": description.strip(),
                "text": text[:5000],  # 限制长度
                "text_length": len(text),
                "images": images[:10],  # 限制数量
                "images_count": len(images),
            }
        except Exception as e:
            return {
                "error": str(e),
                "url": url,
            }
