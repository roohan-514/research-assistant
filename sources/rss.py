import logging
from typing import List, Dict
import feedparser

logger = logging.getLogger(__name__)


class RSSSource:
    def __init__(self):
        self.feeds = []

    def add_feed(self, url: str):
        self.feeds.append(url)

    def search(self, keywords: List[str], max_results: int = 10) -> List[Dict]:
        articles = []
        for feed_url in self.feeds:
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries[:max_results]:
                    title = entry.get("title", "")
                    summary = entry.get("summary", "")
                    if any(kw.lower() in title.lower() or kw.lower() in summary.lower() for kw in keywords):
                        articles.append({
                            "title": title,
                            "url": entry.get("link", ""),
                            "abstract": summary,
                            "published": entry.get("published", ""),
                            "source": f"rss:{feed_url}",
                            "full_text": None,
                        })
            except Exception as e:
                logger.error(f"RSS feed {feed_url} failed: {e}")
        logger.info(f"Found {len(articles)} articles from RSS feeds")
        return articles[:max_results]
