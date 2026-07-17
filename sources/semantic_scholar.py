import logging
from typing import List, Dict
import requests

logger = logging.getLogger(__name__)


class SemanticScholarSource:
    BASE_URL = "https://api.semanticscholar.org/graph/v1"

    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "ResearchAssistant/1.0"})
        if api_key:
            self.session.headers.update({"x-api-key": api_key})

    def search(self, keywords: List[str], max_results: int = 10) -> List[Dict]:
        query = " ".join(keywords)
        params = {
            "query": query,
            "limit": min(max_results, 100),
            "fields": "title,authors,abstract,url,externalIds,publicationDate,citationCount"
        }
        logger.info(f"Searching Semantic Scholar for: {query}")
        try:
            resp = self.session.get(f"{self.BASE_URL}/paper/search", params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            articles = []
            for paper in data.get("data", []):
                articles.append({
                    "title": paper.get("title", ""),
                    "authors": [a.get("name", "") for a in paper.get("authors", [])],
                    "abstract": paper.get("abstract", ""),
                    "url": f"https://www.semanticscholar.org/paper/{paper.get('paperId', '')}",
                    "external_ids": paper.get("externalIds", {}),
                    "published": paper.get("publicationDate", ""),
                    "citation_count": paper.get("citationCount", 0),
                    "source": "semantic_scholar",
                    "full_text": None,
                })
            logger.info(f"Found {len(articles)} articles from Semantic Scholar")
            return articles
        except Exception as e:
            logger.error(f"Semantic Scholar search failed: {e}")
            return []
