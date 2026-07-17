import logging
from typing import List, Dict
import arxiv

logger = logging.getLogger(__name__)


class ArxivSource:
    def __init__(self):
        self.client = arxiv.Client(page_size=50, delay_seconds=3, num_retries=3)

    def search(self, keywords: List[str], max_results: int = 10) -> List[Dict]:
        query = " OR ".join(f'"{kw}"' for kw in keywords)
        logger.info(f"Searching arXiv for: {query}")
        try:
            search = arxiv.Search(query=query, max_results=max_results, sort_by=arxiv.SortCriterion.SubmittedDate)
            articles = []
            for result in self.client.results(search):
                articles.append({
                    "title": result.title,
                    "authors": [a.name for a in result.authors],
                    "abstract": result.summary,
                    "url": result.entry_id,
                    "pdf_url": result.pdf_url,
                    "published": result.published.isoformat(),
                    "updated": result.updated.isoformat(),
                    "categories": result.categories,
                    "source": "arxiv",
                    "full_text": None,
                })
            logger.info(f"Found {len(articles)} articles from arXiv")
            return articles
        except Exception as e:
            logger.error(f"arXiv search failed: {e}")
            return []
