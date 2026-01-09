import httpx
from bs4 import BeautifulSoup
from readability import Document as ReadabilityDocument
import logging
from typing import Optional, Dict
import random

# 配置日志
logger = logging.getLogger(__name__)

class ContentCrawler:
    """
    网页内容抓取服务
    针对低配服务器优化：
    1. 默认使用 httpx (轻量级)
    2. 增强了 Headers 和 SSL 处理，提高成功率
    """
    
    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        # 轮询 User-Agent 列表，模拟不同浏览器
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0"
        ]

    def _get_headers(self, url: str = None) -> Dict[str, str]:
        ua = random.choice(self.user_agents)
        headers = {
            "User-Agent": ua,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        }
        if url:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            headers["Referer"] = f"{parsed.scheme}://{parsed.netloc}/"
        return headers

    async def fetch_and_parse(self, url: str) -> Dict[str, Optional[str]]:
        """
        抓取并解析 URL 内容
        返回字典: { "title": str, "content": str, "summary": str }
        """
        try:
            # 禁用 HTTP/2 (httpx 默认开启，但部分服务器兼容性不佳)
            # 忽略 SSL 证书错误 (verify=False)，增加抓取成功率
            async with httpx.AsyncClient(
                follow_redirects=True, 
                timeout=self.timeout,
                verify=False,
                http2=False,
                cookies={"__zse_ck": "001"} # 知乎简单 bypass 尝试
            ) as client:
                response = await client.get(url, headers=self._get_headers(url))
                response.raise_for_status()
                
                # 自动检测编码，优先使用 chardet/charset_normalizer 如果安装了的话
                # httpx 默认的 encoding 推断有时不准，特别是中文 GBK/GB2312
                # 这里简单处理：如果 header 没指定 charset，优先尝试 utf-8，失败则尝试 gbk
                if response.encoding == "ISO-8859-1": # httpx 默认 fallback
                    response.encoding = None # 强制重新检测
                
                # 尝试获取文本
                try:
                    html_content = response.text
                except Exception:
                    # 如果解码失败，尝试常见的中文编码
                    html_content = response.content.decode("gb18030", errors="replace")

            # 1. 使用 readability 提取正文
            # Readability 处理某些空页面可能会报错，加保护
            try:
                doc = ReadabilityDocument(html_content)
                title = doc.title()
                summary = doc.summary() # 这是带 HTML 标签的 summary
                
                # 如果 summary 太短，可能是提取失败，强制 fallback
                if len(summary) < 200: 
                    raise ValueError("Summary too short")
            except Exception as e:
                # Fallback: 如果 readability 失败，直接用 bs4 提取 body
                # logger.warning(f"Readability failed for {url}, falling back to simple extraction: {e}")
                soup = BeautifulSoup(html_content, "html.parser")
                title = soup.title.string if soup.title else url
                # 尝试提取 description meta 作为补充
                meta_desc = soup.find("meta", attrs={"name": "description"})
                desc_text = meta_desc["content"] if meta_desc else ""
                
                summary = str(soup.body) if soup.body else ""
                if not summary and desc_text:
                    summary = f"<p>{desc_text}</p>"


            # 2. 清洗 HTML 获取纯文本
            soup = BeautifulSoup(summary, "html.parser")
            # 移除 script 和 style 标签
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
                
            clean_text = soup.get_text(separator="\n", strip=True)
            
            # 3. 简单的摘要生成 (取前 200 字)
            short_summary = clean_text[:200] + "..." if len(clean_text) > 200 else clean_text

            # 如果内容为空，但有标题，允许通过（可能是纯图片站或 SPA）
            if not clean_text:
                if title and title != url:
                     logger.warning(f"Content empty for {url}, but title found: {title}")
                else:
                    raise ValueError("Extracted content is empty (possible dynamic rendering or anti-bot)")

            return {
                "title": title,
                "content": clean_text,  # 纯文本用于全文检索
                "raw_html": summary,    # 保留部分 HTML 结构用于展示 (可选)
                "summary": short_summary
            }

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching {url}: {e}")
            raise ValueError(f"HTTP Error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")
            raise e

# 单例实例
crawler = ContentCrawler()
