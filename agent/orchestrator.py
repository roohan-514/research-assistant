import asyncio
import logging
from typing import List, Dict
from datetime import datetime
from langgraph.graph import StateGraph, END

from sources.arxiv import ArxivSource
from sources.semantic_scholar import SemanticScholarSource
from sources.web_scraper import WebScraper
from processing.summarizer import Summarizer
from processing.synthesizer import Synthesizer
from storage.vector_store import VectorStore
from output.report_gen import ReportGenerator
from notifications.email import EmailNotifier
from config.settings import Settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class ResearchState:
    def __init__(self, topic: Dict):
        self.topic = topic
        self.raw_articles: List[Dict] = []
        self.synthesized_report: str = ""
        self.vector_ids: List[str] = []
        self.errors: List[str] = []


def create_research_graph():
    g = StateGraph(ResearchState)

    g.add_node("discover", discover_articles)
    g.add_node("extract", extract_content)
    g.add_node("summarize", summarize_articles)
    g.add_node("synthesize", synthesize_findings)
    g.add_node("store", store_results)
    g.add_node("report", generate_report)
    g.add_node("notify", send_notification)

    g.set_entry_point("discover")
    g.add_edge("discover", "extract")
    g.add_edge("extract", "summarize")
    g.add_edge("summarize", "synthesize")
    g.add_edge("synthesize", "store")
    g.add_edge("store", "report")
    g.add_edge("report", "notify")
    g.add_edge("notify", END)

    return g.compile()


def discover_articles(state: ResearchState) -> ResearchState:
    logger.info(f"Discovering articles for topic: {state.topic['name']}")
    keywords = state.topic.get("keywords", [])
    sources = state.topic.get("sources", ["arxiv"])

    for source_name in sources:
        try:
            if source_name == "arxiv":
                source = ArxivSource()
            elif source_name == "semantic_scholar":
                source = SemanticScholarSource()
            elif source_name == "web":
                source = WebScraper()
            else:
                continue
            articles = source.search(keywords, max_results=10)
            state.raw_articles.extend(articles)
        except Exception as e:
            state.errors.append(f"Source {source_name} failed: {e}")
            logger.error(f"Source {source_name} failed: {e}")

    logger.info(f"Found {len(state.raw_articles)} articles")
    return state


def extract_content(state: ResearchState) -> ResearchState:
    logger.info("Extracting full content from articles")
    for article in state.raw_articles:
        if not article.get("full_text"):
            try:
                scraper = WebScraper()
                article["full_text"] = scraper.extract_text(article.get("url", ""))
            except Exception as e:
                article["full_text"] = article.get("abstract", "")
    return state


def summarize_articles(state: ResearchState) -> ResearchState:
    logger.info("Summarizing articles")
    summarizer = Summarizer()
    for article in state.raw_articles:
        if article.get("full_text"):
            article["summary"] = summarizer.summarize(article["full_text"])
    return state


def synthesize_findings(state: ResearchState) -> ResearchState:
    logger.info("Synthesizing findings across all articles")
    synthesizer = Synthesizer()
    state.synthesized_report = synthesizer.synthesize(
        topic=state.topic["name"],
        articles=state.raw_articles
    )
    return state


def store_results(state: ResearchState) -> ResearchState:
    logger.info("Storing results in vector database")
    store = VectorStore()
    for article in state.raw_articles:
        vid = store.store_article(article)
        state.vector_ids.append(vid)
    return state


def generate_report(state: ResearchState) -> ResearchState:
    logger.info("Generating report")
    generator = ReportGenerator()
    generator.generate(
        topic=state.topic["name"],
        articles=state.raw_articles,
        synthesis=state.synthesized_report
    )
    return state


def send_notification(state: ResearchState) -> ResearchState:
    logger.info("Sending notification")
    notifier = EmailNotifier()
    notifier.send(
        subject=f"Research Digest: {state.topic['name']}",
        body=state.synthesized_report,
        recipients=Settings().notifications.email_recipients
    )
    return state


async def run_research_cycle(topics: List[Dict]) -> None:
    graph = create_research_graph()
    for topic in topics:
        logger.info(f"Starting research cycle for: {topic['name']}")
        initial_state = ResearchState(topic)
        result = await graph.arun(initial_state)
        if result.errors:
            logger.warning(f"Completed with errors: {result.errors}")
        logger.info(f"Finished research cycle for: {topic['name']}")


if __name__ == "__main__":
    settings = Settings()
    asyncio.run(run_research_cycle(settings.topics))
