import logging
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

logger = logging.getLogger(__name__)


class Summarizer:
    def __init__(self, model: str = "gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model, temperature=0.2)
        self.summary_prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a research summarizer. Given a text, produce a concise 3-5 sentence "
                       "summary capturing key findings, methods, and conclusions."),
            ("human", "Text:\n\n{text}\n\nSummary:")
        ])
        self.chain = self.summary_prompt | self.llm

    def summarize(self, text: str, max_chars: int = 15000) -> str:
        if not text or len(text.strip()) < 100:
            return text[:500] if text else "No content available."
        text = text[:max_chars]
        try:
            response = self.chain.invoke({"text": text})
            return response.content.strip()
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return text[:500]
