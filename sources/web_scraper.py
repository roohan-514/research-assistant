import logging
from typing import List, Dict
import trafilatura
import requests
from bs4 import BeautifulSoup
from googlesearch import search as google_search

logger = logging.getLogger(__name__)


class WebScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    def search(self, keywords: List[str], max_results: int = 10) -> List[Dict]:
        query = " ".join(keywords)
        logger.info(f"Searching web for: {query}")
        articles = []
        try:
            urls = list(google_search(query, num_results=max_results))
            for url in urls:
                content = self.extract_text(url)
                articles.append({
                    "title": self.extract_title(url),
                    "url": url,
                    "source": "web",
                    "full_text": content,
                    "abstract": content[:500] if content else "",
                })
            logger.info(f"Found {len(articles)} web articles")
        except Exception as e:
            logger.error(f"Web search failed: {e}")
        return articles

    def extract_text(self, url: str) -> str:
        try:
            resp = self.session.get(url, timeout=15)
            resp.raise_for_status()
            return trafilatura.extract(resp.text, include_links=False, include_images=False) or ""
        except Exception as e:
            logger.debug(f"Failed to extract text from {url}: {e}")
            return ""

    def extract_title(self, url: str) -> str:
        try:
            resp = self.session.get(url, timeout=10)
            soup = BeautifulSoup(resp.text, "html.parser")
            title_tag = soup.find("title")
            return title_tag.text.strip() if title_tag else url
        except Exception:
            return url
