import logging
from typing import List, Dict
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

logger = logging.getLogger(__name__)


class Synthesizer:
    def __init__(self, model: str = "gpt-4o"):
        self.llm = ChatOpenAI(model=model, temperature=0.3)
        self.synth_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a research synthesis expert. Given a topic and multiple article summaries, "
                       "produce a coherent synthesis report that identifies themes, conflicting findings, "
                       "gaps, and future directions. Format in markdown."),
            ("human", "Topic: {topic}\n\nArticles:\n{articles}\n\n"
                       "Synthesize these findings into a comprehensive report:")
        ])
        self.chain = self.synth_prompt | self.llm

    def synthesize(self, topic: str, articles: List[Dict]) -> str:
        if not articles:
            return f"# Research Synthesis: {topic}\n\nNo articles found for this topic."
        articles_text = "\n\n".join([
            f"**{a.get('title', 'Untitled')}**\n"
            f"Source: {a.get('source', 'Unknown')}\n"
            f"Summary: {a.get('summary', a.get('abstract', 'No summary'))[:1000]}"
            for a in articles[:20]
        ])
        try:
            response = self.chain.invoke({"topic": topic, "articles": articles_text})
            return response.content.strip()
        except Exception as e:
            logger.error(f"Synthesis failed: {e}")
            return f"# Research Synthesis: {topic}\n\nSynthesis failed. Collected {len(articles)} articles."
